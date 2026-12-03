"""Weekly snapshot of our own channel: every upload (long videos and Shorts) with views, likes,
comments, age and views per day, plus the change since the previous snapshot.

Free Data API quota (a few units). No Analytics scope, so CTR and retention are not available here;
views/day, week-over-week growth, likes per 1K views and comments are the proxies.
Writes radar/own-stats.json (history, last 26 snapshots) and docs/own-stats.md (read by prompts/improve.md).
"""
from __future__ import annotations

import re
from datetime import datetime, timezone

import requests

from common import ROOT, load_json, log, save_json
from upload import access_token

API = "https://www.googleapis.com/youtube/v3"
HIST = ROOT / "radar" / "own-stats.json"


def secs(iso: str) -> int:
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def get(h: dict, path: str, **params) -> dict:
    """GET that aborts the run on any HTTP or API error, so an incomplete snapshot is never saved."""
    r = requests.get(f"{API}/{path}", params=params, headers=h, timeout=30)
    r.raise_for_status()
    j = r.json()
    if "error" in j:
        raise RuntimeError(f"{path}: {j['error']}")
    return j


def main() -> None:
    h = {"Authorization": f"Bearer {access_token()}"}
    ch = get(h, "channels", part="statistics,contentDetails", mine="true")["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        p = {"part": "contentDetails", "playlistId": up, "maxResults": 50, **({"pageToken": page} if page else {})}
        r = get(h, "playlistItems", **p)
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        page = r.get("nextPageToken")
        if not page:
            break
    now = datetime.now(timezone.utc)
    vids = []
    for i in range(0, len(ids), 50):
        r = get(h, "videos", part="snippet,statistics,contentDetails,status", id=",".join(ids[i:i + 50]))
        for v in r["items"]:
            if v["status"].get("privacyStatus") != "public":
                continue
            st, sn = v["statistics"], v["snippet"]
            age = max((now - datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400, 0.5)
            views = int(st.get("viewCount", 0))
            vids.append({"id": v["id"], "title": sn["title"], "published": sn["publishedAt"][:10],
                         "short": secs(v["contentDetails"]["duration"]) <= 180, "views": views,
                         "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0)),
                         "age_days": round(age, 1), "views_per_day": round(views / age, 1)})
    hist = load_json(HIST, {"snapshots": []})
    prev = {v["id"]: v for v in (hist["snapshots"][-1]["videos"] if hist["snapshots"] else [])}
    for v in vids:
        v["views_week"] = v["views"] - prev[v["id"]]["views"] if v["id"] in prev else None
    snap = {"date": str(now.date()), "subscribers": int(ch["statistics"].get("subscriberCount", 0)),
            "channel_views": int(ch["statistics"].get("viewCount", 0)), "videos": vids}
    last = hist["snapshots"][-1] if hist["snapshots"] else {}
    hist["snapshots"] = (hist["snapshots"] + [snap])[-26:]
    save_json(HIST, hist)

    def table(rows):
        out = ["| Views | +week | Views/day | Likes/1K | Comments | Age d | Title |", "|---|---|---|---|---|---|---|"]
        for v in sorted(rows, key=lambda v: -v["views_per_day"]):
            lk = round(1000 * v["likes"] / v["views"], 1) if v["views"] else 0
            wk = "new" if v["views_week"] is None else f"{v['views_week']:+,}"
            out.append(f"| {v['views']:,} | {wk} | {v['views_per_day']} | {lk} | {v['comments']} | {v['age_days']} | "
                       f"[{v['title']}](https://youtu.be/{v['id']}) |")
        return out
    subs_delta = (f" ({snap['subscribers'] - last['subscribers']:+,} since {last['date']})" if last else "")
    md = [f"# Own channel stats, {snap['date']}", "",
          f"Subscribers: {snap['subscribers']:,}{subs_delta}. Channel views: {snap['channel_views']:,}.",
          "No CTR or retention here (no Analytics scope); use views/day, week growth, likes and comments as proxies.",
          "", "## Long videos", ""] + table([v for v in vids if not v["short"]]) + \
         ["", "## Shorts", ""] + table([v for v in vids if v["short"]])
    (ROOT / "docs" / "own-stats.md").write_text("\n".join(md) + "\n")
    log(f"stats: {len(vids)} public videos, {snap['subscribers']} subscribers")


if __name__ == "__main__":
    main()
