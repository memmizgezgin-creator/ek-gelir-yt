"""YouTube Shorts from a finished long episode.

python shorts.py render <id> <long.mp4>   -> out/<id>/shorts/<id>-short-<n>.mp4 (1080x1920, under 60 s), queue entries
python shorts.py post-next [count]        -> uploads the oldest pending Short(s) from shorts/queue.json (public),
                                             adds a comment pointing to the full episode, lists it in docs/studio-queue.md
python shorts.py links                    -> every posted Short: long video link in the description and in our comment
                                             (added where missing), Studio rows for Related video and pinning
python shorts.py studio-rows              -> only the docs/studio-queue.md rows (no API)

A Short waits in the queue until its long video is public (upload.json publish_at), so its link never opens a
private video. The API cannot set a Short's Related video or pin a comment; the daily Studio task does both from
the docs/studio-queue.md table.

A film whose picture is not 16:9 footage with captions at the bottom (the drawn films) gives per pick "crop_y"
(top of the 770 row picture band) and "crops": [[film second, x, width], ...], one window per shot, chosen by
looking at the frames so no label is cut.

Input: out/<id>/shorts.json (picked by Claude, prompts/shorts-pick.md), out/<id>/timeline.json, out/<id>/upload.json.
The vertical frame: blurred fill, the 16:9 picture in the middle (its old small captions cropped away), a hook title
on top, large word-by-word captions below, and a "full story on the channel" line.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

from common import OUT, ROOT, fail, find_script, load_json, log, parse_script, save_json

W, H = 1080, 1920
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
QUEUE = ROOT / "shorts" / "queue.json"
MIN_S, MAX_S = 30.0, 56.0   # plus the CTA_S end card, total stays under 60 s; Studio 2026-12-03: 50-55 s Shorts retain best on this channel
FG_CROP_W, FG_CROP_H = 1920, 790   # top 790 rows (the long video's own captions sit below), a little trimmed at the sides
BOX_Y, BOX_H = 540, 850  # per-shot crops: the box the picture is centred in
BOX_CAP_MARGIN_V = 400
FG_Y = 610               # where the picture sits in the vertical frame
CAP_MARGIN_V = 500       # captions: bottom margin in the 1920 high frame


def overlay_png(hook: str, dst: Path, tag_y: int = 0) -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    words = hook.upper().split()
    lines, cur = [], ""
    size = 96
    f = ImageFont.truetype(BOLD, size)
    for w in words:                      # wrap to max ~ W-120 px
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > W - 120 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    while size > 56 and max(d.textlength(l, font=ImageFont.truetype(BOLD, size)) for l in lines) > W - 120:
        size -= 6
    f = ImageFont.truetype(BOLD, size)
    y = 330 - (len(lines) * (size + 18)) // 2
    for i, l in enumerate(lines):
        tw = d.textlength(l, font=f)
        x = (W - tw) / 2
        d.rectangle([x - 26, y - 10, x + tw + 26, y + size + 14], fill=(15, 12, 10, 215))
        d.text((x, y), l, font=f, fill=(255, 200, 40) if i == len(lines) - 1 else (255, 255, 255))
        y += size + 24
    f2 = ImageFont.truetype(SERIF_BOLD, 40)
    tag = "Full story on Lost Tool Archive"
    tw = d.textlength(tag, font=f2)
    d.text(((W - tw) / 2, tag_y or FG_Y + round(FG_CROP_H * W / FG_CROP_W) + 28), tag, font=f2, fill=(235, 230, 220), stroke_width=3, stroke_fill=(0, 0, 0))
    img.save(dst)


def cta_png(vid: str, dst: Path, question: str = "") -> None:
    """End card for the last seconds of a Short: the open question the Short stopped on, and where the answer is.
    Studio data 2026-12-03: Shorts carry the channel but almost nobody moves on to the long video or subscribes.
    Ask Studio 2026-12-14: end Shorts on an open loop and point to the Related video link."""
    from series import find
    s, n, total = find(vid)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    q = question.strip().upper()
    lines = []
    if q:  # the question in one or two lines at 64 px, split at the word nearest the middle
        f = ImageFont.truetype(BOLD, 64)
        words = q.split()
        parts = [q]
        if d.textlength(q, font=f) > W - 140 and len(words) > 1:
            cut = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(q) / 2))
            parts = [" ".join(words[:cut]), " ".join(words[cut:])]
        lines += [(x, 64, (255, 200, 40)) for x in parts]
    lines += [("THE ANSWER IS IN THE FULL VIDEO" if q else "WATCH THE FULL STORY", 70 if q else 92, (255, 255, 255) if q else (255, 200, 40)),
              ("tap the linked video on this Short", 46, (255, 255, 255))]
    lines.append((f"Part {n} of {total}: {s['title']}" if s else "New engineering history every week", 48, (235, 230, 220)))
    lines.append(("SUBSCRIBE", 70, (255, 255, 255)))
    y = 1180 - (110 if q else 0)
    d.rectangle([40, y - 40, W - 40, y + 470 + (110 if q else 0)], fill=(15, 12, 10, 225))
    for text, size, col in lines:
        f = ImageFont.truetype(BOLD, size)
        while d.textlength(text, font=f) > W - 140 and size > 30:
            size -= 4
            f = ImageFont.truetype(BOLD, size)
        tw = d.textlength(text, font=f)
        if text == "SUBSCRIBE":
            d.rounded_rectangle([(W - tw) / 2 - 40, y - 12, (W + tw) / 2 + 40, y + size + 18], radius=18, fill=(204, 0, 0, 255))
        d.text(((W - tw) / 2, y), text, font=f, fill=col)
        y += size + 48
    img.save(dst)


CTA_S = 3.0  # seconds the end card is held after the narration (frozen last frame), so it never covers captions


def ass_time(t: float) -> str:
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def captions_ass(sents: list[dict], t0: float, dst: Path, margin_v: int = CAP_MARGIN_V) -> None:
    """Word groups of up to 3 words, timed by character share inside each sentence."""
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,DejaVu Sans,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,2,2,70,70,{margin_v},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = []
    for s in sents:
        words = s["text"].split()
        groups = [" ".join(words[i:i + 3]) for i in range(0, len(words), 3)]
        total = sum(len(g) + 1 for g in groups)
        t = s["start"] - t0
        dur = s["end"] - s["start"]
        for g in groups:
            d = dur * (len(g) + 1) / total
            ev.append(f"Dialogue: 0,{ass_time(t)},{ass_time(t + d)},Cap,,0,0,0,,{g.replace('{', '(').replace('}', ')')}")
            t += d
    dst.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


def clamp(pick: dict, sents: list[dict]) -> tuple[int, int]:
    a, b = int(pick["first"]), int(pick["last"])
    if not (0 <= a <= b < len(sents)):
        fail(f"short {pick}: sentence range out of bounds")
    while b > a and sents[b]["end"] - sents[a]["start"] + 0.4 > MAX_S:
        b -= 1
    if sents[b]["end"] - sents[a]["start"] < MIN_S:
        fail(f"short {pick}: only {sents[b]['end'] - sents[a]['start']:.1f}s")
    return a, b


def picture_filter(pick: dict, t0: float, dur: float) -> str:
    """[0:v] -> [v1]: blurred fill with the picture on top, either the fixed 16:9 window or one window per shot."""
    crops = pick.get("crops")
    if not crops:
        # both layers come from the top 790 rows, so the long video's own captions never show, not even blurred
        return (f"[0:v]crop={FG_CROP_W}:{FG_CROP_H}:{(1920 - FG_CROP_W) // 2}:0,split[a][b];"
                f"[a]scale=-2:{H},crop={W}:{H},boxblur=30:2,eq=brightness=-0.25[bg];"
                f"[b]scale={W}:-2[fg];"
                f"[bg][fg]overlay=0:{FG_Y}[v1];")
    y = int(pick["crop_y"])
    starts = [min(max(0.0, c[0] - t0), dur) for c in crops]
    starts[0] = 0.0
    out = f"[0:v]crop=1920:770:0:{y},split={len(crops) + 1}[a]" + "".join(f"[s{i}]" for i in range(len(crops))) + ";"
    out += f"[a]scale=-2:{H},crop={W}:{H},boxblur=30:2,eq=brightness=-0.25[bg];"
    for i, (_, x, w) in enumerate(crops):
        end = f":end={starts[i + 1]:.3f}" if i + 1 < len(crops) else ""
        out += (f"[s{i}]trim=start={starts[i]:.3f}{end},setpts=PTS-STARTPTS,crop={w}:770:{x}:0,scale={W}:-2,setsar=1,"
                f"format=rgba,pad={W}:{BOX_H}:0:(oh-ih)/2:color=black@0[f{i}];")
    out += "".join(f"[f{i}]" for i in range(len(crops))) + f"concat=n={len(crops)}:v=1:a=0[fg];"
    return out + f"[bg][fg]overlay=0:{BOX_Y}[v1];"


def render(vid: str, src: Path) -> None:
    tl = load_json(OUT / vid / "timeline.json")
    picks = load_json(OUT / vid / "shorts.json")
    if not tl or not picks:
        fail(f"{vid}: timeline.json or shorts.json missing")
    sents = tl["sentences"]
    year = re.compile(r"\b1[1-9]\d\d\b")
    legacy = vid in os.environ.get("SHORTS_NO_YEARS", "").split()
    dst_dir = OUT / vid / "shorts"
    dst_dir.mkdir(parents=True, exist_ok=True)
    queue = load_json(QUEUE, [])
    for n, p in enumerate(picks, 1):
        a, b = clamp(p, sents)
        if "answer_at" in p and int(p["answer_at"]) <= b:
            log(f"{vid} short {n}: answer_at {p['answer_at']} is inside the run (last {b}), the Short gives the payoff away")
        if legacy and any(year.search(s["text"]) for s in sents[a:b + 1]):
            log(f"{vid} short {n}: skipped, it says a year and this episode's voice reads years badly")
            continue
        t0, t1 = sents[a]["start"] - 0.15, sents[b]["end"] + 0.45
        boxed = bool(p.get("crops"))
        if boxed and b + 1 < len(sents):
            t1 = min(t1, sents[b + 1]["start"] - 0.08)   # never end (and freeze) on the next shot
        dur = t1 - t0
        fade = 0.18 if boxed else 0.5   # the clipped tail is short: keep the last word
        png, ass, cta = dst_dir / f"overlay-{n}.png", dst_dir / f"cap-{n}.ass", dst_dir / f"cta-{n}.png"
        overlay_png(p["hook"], png, BOX_Y - 62 if boxed else 0)
        cta_png(vid, cta, p.get("question", ""))
        captions_ass(sents[a:b + 1], t0, ass, BOX_CAP_MARGIN_V if boxed else CAP_MARGIN_V)
        out = dst_dir / f"{vid}-short-{n}.mp4"
        filt = (picture_filter(p, t0, dur) +
                f"[v1][1:v]overlay=0:0[v2];"
                f"[v2]subtitles={ass}[v3];"
                f"[v3]tpad=stop_mode=clone:stop_duration={CTA_S}[v4];"
                f"[v4][2:v]overlay=0:0:enable='gte(t,{dur:.2f})'[v];"
                f"[0:a]afade=t=in:d=0.25,afade=t=out:st={dur - fade:.2f}:d={fade},apad=pad_dur={CTA_S}[aud]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
                        "-i", str(png), "-i", str(cta), "-filter_complex", filt, "-map", "[v]", "-map", "[aud]",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-r", "30",
                        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
        log(f"{vid} short {n}: {dur:.1f}s sentences {a}-{b} -> {out.name}")
        key = f"{vid}-{n}"
        old = next((i for i, q in enumerate(queue) if q["key"] == key), None)
        if old is None or queue[old].get("status") != "posted":
            entry = {"key": key, "id": vid, "n": n, "file": out.name, "title": p["title"].strip(),
                     "hook": p["hook"], "seconds": round(dur, 1), "status": "pending"}
            if old is None:
                queue.append(entry)
            else:
                queue[old] = entry   # a re-render keeps its place in the queue
    save_json(QUEUE, queue)


STUDIO = ROOT / "docs" / "studio-queue.md"
ROWS_START, ROWS_END = "<!-- shorts-links -->", "<!-- /shorts-links -->"


def long_live(vid: str) -> bool:
    """The long video is public: it has a URL and its scheduled publish time (if any) has passed."""
    u = load_json(OUT / vid / "upload.json", {})
    if not u.get("url"):
        return False
    at = (u.get("publish_at") or "")[:19]
    return not at or at <= time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())


def ready(queue: list[dict]) -> list[dict]:
    return [q for q in queue if q.get("status") == "pending" and long_live(q["id"])]


def studio_rows(queue: list[dict]) -> None:
    """Adds a row to the Studio table for every posted Short not in it yet (rows already there keep their status)."""
    text = STUDIO.read_text()
    if ROWS_START not in text:
        text = text.rstrip() + "\n\n" + "\n".join([
            "## 3. Shorts: Related video and pinned comment (API cannot do either)",
            "For each row without DONE: Studio > Content > Shorts > the Short > Details > Related video: pick the long video",
            "(search its id or title), Save. Then Comments on that Short: pin our own comment that starts with",
            "\"The answer is in the full story\" (three dots > Pin). Mark the row \"DONE <date>\" when both are set.",
            "Rows are added automatically by shorts.py when a Short is posted (Ask Studio 2026-12-16: 69% of viewers watch",
            "only Shorts; Studio asks for the long video link at the end, in the description and in the pinned comment).",
            "", "| Short | Short id | Related video (long id) | Long video | Status |", "| --- | --- | --- | --- | --- |",
            ROWS_START, ROWS_END, ""])
    head, rest = text.split(ROWS_START, 1)
    rows, tail = rest.split(ROWS_END, 1)
    have = {ln.split("|")[2].strip() for ln in rows.strip().splitlines() if ln.count("|") > 3}
    add = []
    for q in queue:
        if q.get("status") != "posted" or not q.get("video_id") or q["video_id"] in have:
            continue
        long = load_json(OUT / q["id"] / "upload.json", {})
        lid = long.get("url", "").rsplit("/", 1)[-1]
        add.append(f"| {q['key']} {q['title'][:48]} | {q['video_id']} | {lid} | {q['id']} | todo |")
    if add:
        rows = rows.rstrip("\n") + ("\n" if rows.strip() else "") + "\n".join(add) + "\n"
        STUDIO.write_text(head + ROWS_START + ("\n" if not rows.startswith("\n") else "") + rows.lstrip("\n") + ROWS_END + tail)
        log(f"studio-queue: {len(add)} Short rows added")


COMMENT = "The answer is in the full story: {url}"


def full_desc(script_title: str, url: str, vid: str) -> str:
    from series import short_line
    sl = short_line(vid)
    return (f"Full story: {script_title}\n{url}\n\n" + (f"{sl}\n\n" if sl else "") +
            "Lost Tool Archive tells the untold history of inventions, engineering and technology.\n\n"
            "#Shorts #engineering #history #inventions")


def add_comment(auth: dict, vid_id: str, url: str) -> str:
    body = {"snippet": {"videoId": vid_id, "topLevelComment": {"snippet": {"textOriginal": COMMENT.format(url=url)}}}}
    r = requests.post("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet",
                      headers={**auth, "Content-Type": "application/json"}, data=json.dumps(body), timeout=60)
    log(f"comment on {vid_id}: {r.status_code}")
    return r.json().get("id", "") if r.ok else ""


def own_link_comment(auth: dict, vid_id: str, lid: str, me: str) -> bool:
    """True if the channel itself has a top-level comment with the long video id (all pages, viewers' comments ignored)."""
    token = ""
    while True:
        params = {"part": "snippet", "videoId": vid_id, "maxResults": 100}
        if token:
            params["pageToken"] = token
        c = requests.get("https://www.googleapis.com/youtube/v3/commentThreads", params=params, headers=auth, timeout=60).json()
        for t in c.get("items", []):
            sn = t["snippet"]["topLevelComment"]["snippet"]
            if sn.get("authorChannelId", {}).get("value") == me and lid in (sn.get("textOriginal") or sn.get("textDisplay", "")):
                return True
        token = c.get("nextPageToken", "")
        if not token:
            return False


def links() -> None:
    """Backfill: every posted Short gets the long video URL in its description and in our own top-level comment."""
    sys.path.insert(0, str(Path(__file__).parent))
    from upload import access_token
    queue = load_json(QUEUE, [])
    auth = {"Authorization": f"Bearer {access_token()}"}
    api = "https://www.googleapis.com/youtube/v3"
    me = requests.get(f"{api}/channels", params={"part": "id", "mine": "true"}, headers=auth, timeout=60).json()["items"][0]["id"]
    for q in queue:
        if q.get("status") != "posted" or not q.get("video_id") or not long_live(q["id"]):
            continue
        url = load_json(OUT / q["id"] / "upload.json", {})["url"]
        lid = url.rsplit("/", 1)[-1]
        v = requests.get(f"{api}/videos", params={"part": "snippet", "id": q["video_id"]}, headers=auth, timeout=60).json()
        if not v.get("items"):
            log(f"{q['key']}: Short {q['video_id']} not found")
            continue
        sn = v["items"][0]["snippet"]
        if lid not in sn.get("description", ""):
            script = parse_script(find_script(q["id"]))
            desc = full_desc(script.meta.get("title", ""), url, q["id"])
            if sn.get("description", "").strip():
                desc = desc.split("\n\n", 1)[0] + "\n\n" + sn["description"]   # keep what was there, link on top
            body = {"id": q["video_id"], "snippet": {k: sn[k] for k in ("title", "categoryId", "tags", "defaultLanguage",
                                                                       "defaultAudioLanguage") if k in sn}}
            body["snippet"]["description"] = desc[:4900]
            r = requests.put(f"{api}/videos?part=snippet", headers={**auth, "Content-Type": "application/json"},
                             data=json.dumps(body), timeout=60)
            log(f"{q['key']}: description link added: {r.status_code}")
        else:
            log(f"{q['key']}: description has the link")
        if own_link_comment(auth, q["video_id"], lid, me):
            log(f"{q['key']}: our comment with the link is there")
        else:
            cid = add_comment(auth, q["video_id"], url)
            if cid:
                q["comment_id"] = cid
        save_json(QUEUE, queue)
    studio_rows(queue)


def due(count: int, gap_hours: float) -> str:
    """Files to post now: none if the last Short went out less than gap_hours ago (cron fires often, posts rarely)."""
    queue = load_json(QUEUE, [])
    last = max((q.get("posted_at", "") for q in queue if q.get("status") == "posted"), default="")
    if last and gap_hours > 0:
        age = (time.time() - time.mktime(time.strptime(last, "%Y-%m-%dT%H:%M:%SZ")) + time.timezone) / 3600
        if age < gap_hours:
            return ""
    return " ".join([q["file"] for q in ready(queue)][:count])


def post_next(count: int) -> None:
    sys.path.insert(0, str(Path(__file__).parent))
    from upload import access_token, resumable_upload
    queue = load_json(QUEUE, [])
    pending = ready(queue)
    if not pending:
        log("shorts: nothing pending whose long video is public")
        return
    token = access_token()
    auth = {"Authorization": f"Bearer {token}"}
    for q in pending[:count]:
        f = ROOT / "shorts" / "files" / q["file"]
        if not f.exists():
            log(f"shorts: {q['file']} not downloaded, skipped")
            continue
        long = load_json(OUT / q["id"] / "upload.json", {})
        script = parse_script(find_script(q["id"]))
        url = long.get("url", "")
        title = q["title"][:88] + " #Shorts"
        desc = full_desc(script.meta.get("title", ""), url, q["id"])
        tags = [t.strip() for t in script.meta.get("tags", "").strip("[]").split(",") if t.strip()][:10]
        meta = {"snippet": {"title": title, "description": desc, "tags": tags + ["shorts"], "categoryId": "27",
                            "defaultLanguage": "en", "defaultAudioLanguage": "en"},
                "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                           "containsSyntheticMedia": True}}
        vid_id = resumable_upload(token, f, meta)
        q.update(status="posted", video_id=vid_id, url=f"https://youtube.com/shorts/{vid_id}",
                 posted_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        log(f"short {q['key']} posted: https://youtube.com/shorts/{vid_id}")
        if url:
            cid = add_comment(auth, vid_id, url)
            if cid:
                q["comment_id"] = cid
        save_json(QUEUE, queue)
    studio_rows(queue)


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "render":
        render(sys.argv[2], Path(sys.argv[3]))
    elif len(sys.argv) >= 4 and sys.argv[1] == "due":
        print(due(int(sys.argv[2]), float(sys.argv[3])))
    elif len(sys.argv) >= 2 and sys.argv[1] == "links":
        links()
    elif len(sys.argv) >= 2 and sys.argv[1] == "studio-rows":
        studio_rows(load_json(QUEUE, []))
    elif len(sys.argv) >= 2 and sys.argv[1] == "post-next":
        post_next(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    else:
        fail(__doc__)
