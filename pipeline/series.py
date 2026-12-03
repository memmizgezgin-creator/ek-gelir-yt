"""Multi-part series (config/series.json), e.g. "The Hardness Race".

Used by upload.py / set_title.py / localize.py / shorts.py for the part tag in the title and the
previous/next block in the description.

`series.py sync` runs after every upload and once a week (series.yml). It needs no manual step:
- creates the series playlist once (id saved in config/series.json),
- keeps the published parts in watch order in that playlist,
- refreshes title and description of every published part, so part N links to part N+1 as soon as it is live,
- appends a "next part is live" line to the channel's own first comment on part N.
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

import requests

from common import OUT, ROOT, SCRIPTS, TOPICS, fail, find_script, load_json, log, parse_script, save_json

SERIES = ROOT / "config" / "series.json"
API = "https://www.googleapis.com/youtube/v3"


def _cfg() -> dict:
    return load_json(SERIES, {"series": []})


def find(vid: str):
    """(series dict, part number from 1, total parts) or (None, 0, 0)."""
    for s in _cfg()["series"]:
        if vid in s["episodes"]:
            return s, s["episodes"].index(vid) + 1, len(s["episodes"])
    return None, 0, 0


def url_of(vid: str) -> str:
    """URL of a PUBLIC upload only; private or unlisted parts are never linked or listed."""
    up = load_json(OUT / vid / "upload.json", {})
    return up.get("url", "") if up.get("privacy", "public") == "public" else ""


def base_title(vid: str) -> str:
    if any(not p.name.endswith("-check.md") for p in SCRIPTS.glob(f"{vid}-*.md")):
        return parse_script(find_script(vid)).meta["title"]
    return next((t["title"] for t in load_json(TOPICS)["topics"] if t["id"] == vid), vid)


def neighbours(s: dict, vid: str) -> tuple[str | None, str | None]:
    """Nearest published part before and after vid (a part still in production is skipped)."""
    i = s["episodes"].index(vid)
    before = [v for v in s["episodes"][:i] if url_of(v)]
    after = [v for v in s["episodes"][i + 1:] if url_of(v)]
    return (before[-1] if before else None), (after[0] if after else None)


def title(vid: str, base: str, limit: int = 100) -> str:
    """Base title plus " | Hardness Race 3/6" when it fits; the hook stays first."""
    s, n, total = find(vid)
    if not s:
        return base[:limit]
    tagged = f"{base} | {s['tag']} {n}/{total}"
    return tagged if len(tagged) <= limit else base[:limit]


def title_part(vid: str, base: str, limit: int = 100) -> str:
    """Localized titles: only the part number, " (3/6)", when it fits."""
    s, n, total = find(vid)
    tagged = f"{base} ({n}/{total})" if s else base
    return tagged if len(tagged) <= limit else base[:limit]


def playlist_url(s: dict) -> str:
    return f"https://www.youtube.com/playlist?list={s['playlist']}" if s.get("playlist") else ""


def block(vid: str) -> list[str]:
    """Description lines (with a leading blank line) or [] when the video is not part of a series."""
    s, n, total = find(vid)
    if not s:
        return []
    lines = ["", f"{s['title']}, part {n} of {total}. {s['description']}"]
    prev, nxt = neighbours(s, vid)
    if prev:
        lines.append(f"Previous part: {base_title(prev)} {url_of(prev)}")
    if nxt:
        lines.append(f"Next part: {base_title(nxt)} {url_of(nxt)}")
    if n < total and not all(url_of(v) for v in s["episodes"][n:]):
        lines.append("New parts are in production. Subscribe so they reach you first.")
    if playlist_url(s):
        lines.append(f"Whole series in order: {playlist_url(s)}")
    return lines


def short_line(vid: str) -> str:
    s, n, total = find(vid)
    if not s:
        return ""
    pl = playlist_url(s)
    return f"Part {n} of {total} of {s['title']}." + (f" Watch the series in order: {pl}" if pl else "")


# ---------------------------------------------------------------- sync (YouTube API)

def _ensure_playlist(h: dict, s: dict) -> None:
    if s.get("playlist"):
        r = requests.get(f"{API}/playlists", params={"part": "id", "id": s["playlist"]}, headers=h, timeout=30)
        r.raise_for_status()  # a failed lookup must never replace a playlist that still exists
        if r.json().get("items"):
            return
        log(f"series {s['key']}: playlist {s['playlist']} confirmed gone, creating a new one")
    body = {"snippet": {"title": s["title"], "description": s["description"], "defaultLanguage": "en"},
            "status": {"privacyStatus": "public"}}
    r = requests.post(f"{API}/playlists", params={"part": "snippet,status"}, json=body, headers=h, timeout=30)
    r.raise_for_status()
    s["playlist"] = r.json()["id"]
    log(f"series {s['key']}: playlist created {s['playlist']}")


def _order_playlist(h: dict, s: dict, video_ids: list[str]) -> None:
    for pos, v in enumerate(video_ids):
        items = requests.get(f"{API}/playlistItems", params={"part": "snippet", "playlistId": s["playlist"],
                             "maxResults": 50}, headers=h, timeout=30).json().get("items", [])
        cur = [i["snippet"]["resourceId"]["videoId"] for i in items]
        if pos < len(cur) and cur[pos] == v:
            continue
        snippet = {"playlistId": s["playlist"], "position": pos,
                   "resourceId": {"kind": "youtube#video", "videoId": v}}
        if v in cur:
            item = items[cur.index(v)]
            r = requests.put(f"{API}/playlistItems", params={"part": "snippet"}, headers=h, timeout=30,
                             json={"id": item["id"], "snippet": snippet})
        else:
            r = requests.post(f"{API}/playlistItems", params={"part": "snippet"}, headers=h, timeout=30,
                              json={"snippet": snippet})
        log(f"series {s['key']}: {v} at position {pos}: HTTP {r.status_code}")


def _link_comment(h: dict, s: dict, vid: str, nxt: str) -> None:
    up = load_json(OUT / vid / "upload.json", {})
    cid = up.get("comment_id")
    if not cid or up.get("next_linked") == nxt or not url_of(nxt):
        return
    marker = f"\n\nNext part of {s['title']} is live: "
    r = requests.get(f"{API}/comments", params={"part": "snippet", "id": cid}, headers=h, timeout=30)
    items = r.json().get("items", []) if r.ok else []
    if not items:
        log(f"series: comment {cid} on {vid} not found")
        return
    # replace an earlier announcement (the next published part can change when a missing part goes live)
    text = items[0]["snippet"]["textOriginal"].split(marker)[0]
    text += f"{marker}{base_title(nxt)} {url_of(nxt)}"
    r = requests.put(f"{API}/comments", params={"part": "snippet"}, headers=h, timeout=30,
                     json={"id": cid, "snippet": {"textOriginal": text}})
    log(f"series: comment on {vid} linked to {nxt}: HTTP {r.status_code}")
    if r.ok:
        up["next_linked"] = nxt
        save_json(OUT / vid / "upload.json", up)


def _localize(vid: str, failed: list[str]) -> None:
    """Localized descriptions carry the series links too. Re-run whenever the English description
    differs from the one last localized successfully, so a failed run is retried next time."""
    if not (OUT / vid / "localizations.json").exists():
        return
    from upload import description
    script = parse_script(find_script(vid))
    digest = hashlib.sha1((title(vid, script.meta["title"]) + description(
        script, load_json(OUT / vid / "credits.json", []))).encode()).hexdigest()
    up = load_json(OUT / vid / "upload.json", {})
    if up.get("localized_digest") == digest:
        return
    r = subprocess.run([sys.executable, "localize.py", vid], cwd=Path(__file__).resolve().parent)
    if r.returncode:
        log(f"series: localize failed for {vid}")
        failed.append(vid)
        return
    up = load_json(OUT / vid / "upload.json", {})
    up["localized_digest"] = digest
    save_json(OUT / vid / "upload.json", up)


def sync() -> None:
    from set_title import update
    from upload import access_token
    h = {"Authorization": f"Bearer {access_token()}"}
    cfg = _cfg()
    failed: list[str] = []
    for s in cfg["series"]:
        live = [v for v in s["episodes"] if url_of(v)]
        if not live:
            continue
        _ensure_playlist(h, s)
        save_json(SERIES, cfg)  # playlist id first, so the descriptions below carry the playlist link
        _order_playlist(h, s, [load_json(OUT / v / "upload.json")["video_id"] for v in live])
        for v in live:
            try:
                update(v, h)
            except SystemExit:
                log(f"series: title/description update failed for {v}")
                failed.append(v)
                continue
            _localize(v, failed)
        for a, b in zip(live, live[1:]):
            _link_comment(h, s, a, b)
    if failed:
        fail(f"series sync incomplete for {', '.join(failed)} (retried on the next run)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "sync":
        sync()
    elif cmd == "show" and len(sys.argv) > 2:
        v = sys.argv[2]
        print(title(v, base_title(v)))
        print("\n".join(block(v)))
    else:
        print("usage: series.py sync | show <id>")
