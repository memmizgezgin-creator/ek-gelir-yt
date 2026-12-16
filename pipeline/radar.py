"""Weekly topic radar: outlier videos (views far above their channel's median).

Uses the free YouTube Data API quota (about 50 units a run). Writes docs/topic-radar.md and
radar/latest.json. The topic itself is what counts: a video at 5x its channel's median
shows the subject pulls viewers, independent of channel size.
"""
from __future__ import annotations

import re
import statistics
from datetime import datetime, timedelta, timezone

import requests

from common import ROOT, load_json, log, save_json
from upload import access_token

API = "https://www.googleapis.com/youtube/v3"


def secs(iso: str) -> int:
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def videos(h, ids):
    out = []
    for i in range(0, len(ids), 50):
        r = requests.get(f"{API}/videos", params={"part": "snippet,statistics,contentDetails",
                         "id": ",".join(ids[i:i + 50])}, headers=h, timeout=30).json()
        out += r.get("items", [])
    return out


def new_channels(h, cfg, now, known):
    """Young channels in our niche whose recent videos already pull views.

    Two search.list calls per query (100 units each), then channels.list for all hits. A channel counts
    when it has at most max_videos uploads and was created within max_age_days: a format that breaks
    out on a young channel works without an existing audience, which is our situation.
    """
    nc = cfg.get("new_channels")
    if not nc:
        return []
    since = (now - timedelta(days=nc.get("recent_days", 30))).strftime("%Y-%m-%dT%H:%M:%SZ")
    best = {}
    for q in nc["queries"]:
        hits = []
        for dur in ("medium", "long"):
            r = requests.get(f"{API}/search", params={"part": "snippet", "q": q, "type": "video", "order": "viewCount",
                             "videoDuration": dur, "publishedAfter": since, "relevanceLanguage": "en",
                             "maxResults": 25}, headers=h, timeout=30).json()
            hits += [x["id"]["videoId"] for x in r.get("items", [])]
        for v in videos(h, list(dict.fromkeys(hits))):
            if secs(v["contentDetails"].get("duration")) <= 180:
                continue
            cid, n = v["snippet"]["channelId"], int(v["statistics"].get("viewCount", 0))
            if n > best.get(cid, {}).get("views", -1):
                best[cid] = {"views": n, "title": v["snippet"]["title"], "url": f"https://youtu.be/{v['id']}", "q": q}
    ids, out = list(best), []
    for i in range(0, len(ids), 50):
        r = requests.get(f"{API}/channels", params={"part": "snippet,statistics", "id": ",".join(ids[i:i + 50])},
                         headers=h, timeout=30).json()
        for ch in r.get("items", []):
            st, sn, b = ch["statistics"], ch["snippet"], best[ch["id"]]
            vids = int(st.get("videoCount", 0))
            age = (now - datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).days
            if (vids <= nc.get("max_videos", 25) and age <= nc.get("max_age_days", 365)
                    and b["views"] >= nc.get("min_views", 20000) and sn["title"] not in known):
                out.append({"channel": sn["title"], "handle": sn.get("customUrl", ""), "videos": vids, "age_days": age,
                            "subs": int(st.get("subscriberCount", 0)), "views": b["views"], "title": b["title"],
                            "url": b["url"], "search": b["q"]})
    out.sort(key=lambda x: -x["views"])
    return out


def main() -> None:
    cfg = load_json(ROOT / "radar" / "channels.json")
    h = {"Authorization": f"Bearer {access_token()}"}
    now = datetime.now(timezone.utc)
    rows, seen_ch = [], []
    for handle in cfg["handles"]:
        r = requests.get(f"{API}/channels", params={"part": "snippet,contentDetails,statistics", "forHandle": handle},
                         headers=h, timeout=30).json()
        if not r.get("items"):
            log(f"radar: {handle} not found")
            continue
        ch = r["items"][0]
        up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        pl = requests.get(f"{API}/playlistItems", params={"part": "contentDetails", "playlistId": up, "maxResults": 50},
                          headers=h, timeout=30).json()
        ids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
        vs = [v for v in videos(h, ids) if secs(v["contentDetails"].get("duration")) > 180]
        views = [int(v["statistics"].get("viewCount", 0)) for v in vs]
        if len(views) < 5:
            continue
        med = statistics.median(views)
        seen_ch.append(f"{ch['snippet']['title']} (median {int(med):,} views over {len(views)} long videos)")
        for v, n in zip(vs, views):
            age = (now - datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).days
            if med and n / med >= cfg["outlier_ratio"] and age >= cfg["min_age_days"]:
                rows.append({"channel": ch["snippet"]["title"], "title": v["snippet"]["title"], "views": n,
                             "ratio": round(n / med, 1), "age_days": age, "url": f"https://youtu.be/{v['id']}"})
    for q in cfg.get("searches", []):
        r = requests.get(f"{API}/search", params={"part": "snippet", "q": q, "type": "video", "order": "viewCount",
                         "videoDuration": "long", "maxResults": 10}, headers=h, timeout=30).json()
        for v in videos(h, [x["id"]["videoId"] for x in r.get("items", [])]):
            rows.append({"channel": v["snippet"]["channelTitle"], "title": v["snippet"]["title"],
                         "views": int(v["statistics"].get("viewCount", 0)), "ratio": None, "age_days": None,
                         "url": f"https://youtu.be/{v['id']}", "search": q})
    abroad = []
    for f in cfg.get("foreign", []):
        found = []
        for q in f["queries"]:
            r = requests.get(f"{API}/search", params={"part": "snippet", "q": q, "type": "video", "order": "viewCount",
                             "relevanceLanguage": f["lang"], "videoDuration": "long", "maxResults": 5},
                             headers=h, timeout=30).json()
            found += [x["id"]["videoId"] for x in r.get("items", [])]
        r = requests.get(f"{API}/search", params={"part": "snippet", "q": f["en"], "type": "video", "order": "viewCount",
                         "relevanceLanguage": "en", "videoDuration": "long", "maxResults": 5}, headers=h, timeout=30).json()
        en = videos(h, [x["id"]["videoId"] for x in r.get("items", [])])
        en_top = max([int(v["statistics"].get("viewCount", 0)) for v in en] or [0])
        for v in videos(h, list(dict.fromkeys(found))):
            abroad.append({"lang": f["lang"], "channel": v["snippet"]["channelTitle"], "title": v["snippet"]["title"],
                           "views": int(v["statistics"].get("viewCount", 0)), "url": f"https://youtu.be/{v['id']}",
                           "en_query": f["en"], "en_top_views": en_top})
    abroad.sort(key=lambda x: -x["views"])
    young = new_channels(h, cfg, now, {c.split(" (median")[0] for c in seen_ch})
    rows.sort(key=lambda x: (x["ratio"] is None, -(x["ratio"] or 0), -x["views"]))
    save_json(ROOT / "radar" / "latest.json", {"date": str(now.date()), "channels": seen_ch, "rows": rows, "abroad": abroad,
                                                 "new_channels": young})
    md = [f"# Topic radar, {now.date()}", "", "Outliers: long videos at {0}x or more of their channel's median views. "
          "Copy the topic type and title pattern, never the content.".format(cfg["outlier_ratio"]), "",
          "Channels checked: " + "; ".join(seen_ch), "", "| Ratio | Views | Channel | Title |", "|---|---|---|---|"]
    md += [f"| {r['ratio']}x | {r['views']:,} | {r['channel']} | [{r['title']}]({r['url']}) |" for r in rows if r["ratio"]]
    md += ["", "## Top search results (by views)", "", "| Views | Channel | Title | Search |", "|---|---|---|---|"]
    md += [f"| {r['views']:,} | {r['channel']} | [{r['title']}]({r['url']}) | {r['search']} |" for r in rows if not r["ratio"]]
    md += ["", "## Popular in other languages", "",
           "Long videos in our niche by views per language, next to the most viewed English video for a similar search. "
           "A big gap means the topic pulls viewers abroad and English has little on it.", "",
           "| Lang | Views | Channel | Title | Top English views for \"query\" |", "|---|---|---|---|---|"]
    md += [f"| {a['lang']} | {a['views']:,} | {a['channel']} | [{a['title']}]({a['url']}) | {a['en_top_views']:,} \"{a['en_query']}\" |"
           for a in abroad[:40]]
    nc = cfg.get("new_channels", {})
    md += ["", "## New channels breaking out", "",
           f"Channels at most {nc.get('max_age_days', 365)} days old with {nc.get('max_videos', 25)} or fewer uploads whose "
           f"video from the last {nc.get('recent_days', 30)} days already has {nc.get('min_views', 20000):,}+ views. "
           "Study the title, thumbnail and first 30 seconds; if one keeps showing up, add its handle to radar/channels.json.", "",
           "| Views | Channel | Age (days) | Videos | Subs | Title | Search |", "|---|---|---|---|---|---|---|"]
    md += [f"| {y['views']:,} | {y['channel']} {y['handle']} | {y['age_days']} | {y['videos']} | {y['subs']:,} | "
           f"[{y['title']}]({y['url']}) | {y['search']} |" for y in young[:20]]
    (ROOT / "docs" / "topic-radar.md").write_text("\n".join(md) + "\n")
    log(f"radar: {sum(1 for r in rows if r['ratio'])} outliers from {len(seen_ch)} channels, {len(young)} new channels")


if __name__ == "__main__":
    main()
