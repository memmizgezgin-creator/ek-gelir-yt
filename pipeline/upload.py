"""Upload to YouTube with the Data API v3 (free quota).

Needs repo secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
(one-time OAuth consent, see docs/setup.md). Privacy comes from the repo
variable YT_PRIVACY: default "public" (Murat, 2026-11-29); set repo variable YT_PRIVACY=private to hold uploads.
Uploads the video, the thumbnail and the SRT captions.
Writes out/<id>/upload.json with the video id.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import requests

from common import OUT, ROOT, find_script, load_json, log, parse_script, save_json, fail
import series

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"
THUMB_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"
CAPTION_URL = "https://www.googleapis.com/upload/youtube/v3/captions"


def access_token() -> str:
    need = ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"]
    missing = [k for k in need if not os.environ.get(k)]
    if missing:
        fail(f"missing secrets: {', '.join(missing)} (one-time OAuth step in docs/setup.md)")
    r = requests.post(TOKEN_URL, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30)
    if r.status_code != 200:
        fail(f"token refresh failed: {r.status_code} {r.text[:300]}")
    return r.json()["access_token"]


def resources(script) -> list[str]:
    """Shop and affiliate links from config/links.json; empty values are left out."""
    cfg = load_json(ROOT / "config" / "links.json", {})
    out = []
    if cfg.get("guide_url"):
        out.append(f"Field guide, From Stellite to PCD (every cutting tool material, history and use): {cfg['guide_url']}")
    if cfg.get("cheat_sheet_url"):
        out.append(f"Free one-page cheat sheet: {cfg['cheat_sheet_url']}")
    if cfg.get("posters_url"):
        out.append(f"Patent drawing posters: {cfg['posters_url']}")
    tag = cfg.get("amazon_tag")
    books = [b.split("=", 1) for b in script.meta.get("books", "").split("|") if "=" in b]
    if tag and books:
        out.append("Further reading (affiliate links, the channel earns a small commission):")
        out += [f"- {t.strip()}: https://www.amazon.{cfg.get('amazon_domain', 'com')}/dp/{a.strip()}?tag={tag}" for t, a in books]
    return ([""] + out) if out else []


HASHTAGS = "#machininghistory #cuttingtools #industrialhistory"
CREDITS_URL = "https://memmizgezgin-creator.github.io/ek-gelir-yt/credits/"


def credits_page(vid: str, title: str, credits: list[dict]) -> None:
    """docs/credits/<vid>.html (GitHub Pages): every image with author, license and source link."""
    import html
    rows = "".join(
        f"<li><a href=\"{html.escape(c['source'])}\">{html.escape(c['title'].removeprefix('File:'))}</a>: "
        f"{html.escape(c['artist'])}, {html.escape(c['license'])}</li>" for c in credits)
    music = load_json(OUT / vid / "music.json", {}).get("credit", "")
    page = (f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>Credits {html.escape(title)}</title><body style='font:15px/1.5 sans-serif;max-width:900px;margin:2em auto;padding:0 1em'>"
            f"<h1>{html.escape(title)}</h1><p>Lost Tool Archive. Image credits (Wikimedia Commons).</p><ol>{rows}</ol>"
            f"<p>{html.escape(music)}</p></body>")
    d = ROOT / "docs" / "credits"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{vid}.html").write_text(page, encoding="utf-8")


def description(script, credits: list[dict]) -> str:
    srcs = [s.strip() for s in script.meta.get("sources", "").split("|") if s.strip()]
    lines = [script.meta.get("summary", "")]
    lines += series.block(script.vid)
    if script.meta.get("comment_question"):
        lines += ["", f"Question for you: {script.meta['comment_question']} Tell us in the comments."]
    lines += resources(script)
    tl = load_json(OUT / script.vid / "timeline.json", {"sections": []})
    if tl["sections"]:
        lines += ["", "Chapters"]
    for i, s in enumerate(tl["sections"]):
        t = 0 if i == 0 else int(s["start"])
        lines.append(f"{t // 60:02d}:{t % 60:02d} {s['title']}")
    lines += ["", "Sources"] + [f"- {s}" for s in srcs]
    music = load_json(OUT / script.vid / "music.json", {})
    if music.get("credit"):
        lines += ["", music["credit"]]
    lines += ["", "Narration is synthetic (text-to-speech). Some illustrations are AI-generated dramatized "
              "reconstructions, not photographs. Script researched and fact-checked by the channel."]
    # image credits last: full list on the credits page, compact lines in the description while they fit
    head = "\n".join(x for x in lines if x is not None).strip()
    tail = "\n\n" + HASHTAGS
    if credits:
        cl = ["", f"Image credits (Wikimedia Commons), full list: {CREDITS_URL}{script.vid}.html"]
        # licenses that require attribution first, public domain after
        for c in sorted(credits, key=lambda c: "public domain" in c.get("license", "").lower() or "cc0" in c.get("license", "").lower()):
            line = f"- {c['title'].removeprefix('File:')[:90]}: {c['artist'][:60]}, {c['license']}"
            if len(head) + len("\n".join(cl)) + len(line) + len(tail) + 40 > 4900:
                cl.append("- more on the credits page")
                break
            cl.append(line)
        head += "\n" + "\n".join(cl)
    else:
        txt = OUT / script.vid / "credits.txt"
        if txt.exists():
            head += "\n\n" + txt.read_text(encoding="utf-8").strip()
    text = (head[:4900 - len(tail)] + tail).strip()
    return text[:4900]


def resumable_upload(token: str, path, meta: dict) -> str:
    size = os.path.getsize(path)
    r = requests.post(f"{UPLOAD_URL}?uploadType=resumable&part=snippet,status",
                      headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                               "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                      data=json.dumps(meta), timeout=60)
    if r.status_code != 200:
        fail(f"upload init failed: {r.status_code} {r.text[:400]}")
    loc = r.headers["Location"]
    for attempt in range(5):
        with open(path, "rb") as f:
            r = requests.put(loc, headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4"},
                             data=f, timeout=3600)
        if r.status_code in (200, 201):
            return r.json()["id"]
        log(f"upload attempt {attempt + 1} failed: {r.status_code}")
        time.sleep(10 * (attempt + 1))
    fail(f"upload failed: {r.status_code} {r.text[:400]}")
    return ""


def taken_slots(skip: str = "") -> set[str]:
    """publishAt times already given to other episodes (out/*/upload.json), so two videos never share a day."""
    return {d["publish_at"] for f in OUT.glob("*/upload.json") if f.parent.name != skip
            for d in [load_json(f, {})] if d.get("publish_at")}


def next_publish_slot(vid: str = "") -> str | None:
    """Next free 15:30 Europe/Amsterdam on a publishing weekday, at least 30 minutes away, as a UTC ISO string.
    Studio: viewers are busiest 16:00 to 22:00 (weekends 17:00 to 21:00), so go live just before.
    Murat 2026-12-17: two long videos a week instead of one a day, more time for title, thumbnail and the first
    30 s. PUBLISH_WEEKDAYS lists the days (Monday=0), default Tuesday and Friday. A day that already has a
    scheduled or published episode is skipped. YT_SCHEDULE=off publishes immediately."""
    if os.environ.get("YT_SCHEDULE", "") == "off":
        return None
    from datetime import datetime, timedelta, timezone
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Amsterdam")
    now = datetime.now(tz)
    slot = now.replace(hour=15, minute=30, second=0, microsecond=0)
    if slot < now + timedelta(minutes=30):
        slot += timedelta(days=1)
    days = {int(d) for d in os.environ.get("PUBLISH_WEEKDAYS", "1,4").split(",") if d.strip().isdigit()} or {1, 4}
    taken = taken_slots(vid)
    while True:
        iso = slot.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        if slot.weekday() in days and iso not in taken:
            return iso
        slot = (slot + timedelta(days=1)).replace(hour=15, minute=30)   # replace() keeps 15:30 across DST


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    args = ap.parse_args()
    script_path = find_script(args.vid)
    script = parse_script(script_path)
    gate = load_json(OUT / args.vid / "gate.json", {})
    if not gate.get("passed"):
        fail("quality gate not passed, refusing to upload")
    privacy = os.environ.get("YT_PRIVACY", "private")
    publish_at = next_publish_slot(args.vid) if privacy == "public" else None
    old = load_json(OUT / args.vid / "upload.json", {})
    credits = load_json(OUT / args.vid / "credits.json", [])
    token = access_token()
    meta = {
        "snippet": {"title": series.title(args.vid, script.meta["title"]), "description": description(script, credits),
                    "tags": [t.strip() for t in script.meta.get("tags", "").split(",") if t.strip()],
                    "categoryId": "27", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": "private" if publish_at else privacy, "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True},
    }
    if publish_at:  # goes public by itself at the audience's busy time (Studio 2026-12-12)
        meta["status"]["publishAt"] = publish_at
        log(f"scheduled to go public at {publish_at}")
    mp4 = OUT / f"{script_path.stem}.mp4"
    if not mp4.exists():
        mp4 = next(OUT.glob(f"{args.vid}-*.mp4"))
    credits_page(args.vid, script.meta["title"], credits)
    vid_id = resumable_upload(token, mp4, meta)
    log(f"uploaded {vid_id} as {privacy}")
    try:  # topic group playlist (config/playlists.json, made by channel_setup.py)
        from channel_setup import add_to_playlist
        grp = next((t.get("group") for t in load_json(ROOT / "topics.json")["topics"] if t["id"] == args.vid), None)
        pl = load_json(ROOT / "config" / "playlists.json", {}).get(grp)
        if pl:
            add_to_playlist({"Authorization": f"Bearer {token}"}, pl, vid_id)
    except Exception as e:
        log(f"playlist add skipped: {e}")
    auth = {"Authorization": f"Bearer {token}"}
    thumb = OUT / args.vid / "thumbnail.jpg"
    if thumb.exists():
        r = requests.post(f"{THUMB_URL}?videoId={vid_id}", headers={**auth, "Content-Type": "image/jpeg"},
                          data=thumb.read_bytes(), timeout=60)
        log(f"thumbnail: {r.status_code}" + ("" if r.ok else f" {r.text[:200]} (custom thumbnails need a verified channel)"))
    srt = OUT / args.vid / f"{args.vid}.srt"
    if srt.exists():
        boundary = "ekgeliryt"
        body = (f"--{boundary}\r\nContent-Type: application/json\r\n\r\n"
                + json.dumps({"snippet": {"videoId": vid_id, "language": "en", "name": "English"}})
                + f"\r\n--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n"
                + srt.read_text(encoding="utf-8") + f"\r\n--{boundary}--")
        r = requests.post(f"{CAPTION_URL}?uploadType=multipart&part=snippet",
                          headers={**auth, "Content-Type": f"multipart/related; boundary={boundary}"},
                          data=body.encode("utf-8"), timeout=60)
        log(f"captions: {r.status_code}")
    save_json(OUT / args.vid / "upload.json", {"video_id": vid_id, "privacy": privacy,
                                              "url": f"https://youtu.be/{vid_id}", "publish_at": publish_at})
    # replace mode: the new upload worked, now remove the older upload of the same episode
    if os.environ.get("REPLACE_OLD") == "1" and old.get("video_id") and old["video_id"] != vid_id:
        r = requests.delete("https://www.googleapis.com/youtube/v3/videos", params={"id": old["video_id"]},
                            headers=auth, timeout=60)
        log(f"replaced: deleted old upload {old['video_id']}: {r.status_code}")


if __name__ == "__main__":
    main()
