"""Read-only audit of the channel and every upload (YouTube Data API, ~1-2K quota units).

Writes out/audit.json and prints a short per-video line. Changes nothing.
"""
from __future__ import annotations

import json

import requests

from common import OUT, log, save_json
from upload import access_token

API = "https://www.googleapis.com/youtube/v3"


def get(h, path, **params):
    r = requests.get(f"{API}/{path}", params=params, headers=h, timeout=30)
    return r.json()


def main() -> None:
    h = {"Authorization": f"Bearer {access_token()}"}
    ch = get(h, "channels", part="snippet,brandingSettings,status,contentDetails,localizations,statistics,topicDetails",
             mine="true")["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        p = {"part": "contentDetails", "playlistId": uploads, "maxResults": 50}
        if page:
            p["pageToken"] = page
        r = get(h, "playlistItems", **p)
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        page = r.get("nextPageToken")
        if not page:
            break
    vids = []
    for i in range(0, len(ids), 50):
        vids += get(h, "videos", part="snippet,status,contentDetails,localizations,statistics,topicDetails",
                    id=",".join(ids[i:i + 50])).get("items", [])
    for v in vids:
        v["captions"] = [c["snippet"] for c in get(h, "captions", part="snippet", videoId=v["id"]).get("items", [])]
    pls = get(h, "playlists", part="snippet,status,contentDetails,localizations", mine="true", maxResults=50).get("items", [])
    save_json(OUT / "audit.json", {"channel": ch, "videos": vids, "playlists": pls})
    b = ch.get("brandingSettings", {}).get("channel", {})
    log(f"channel {ch['snippet']['title']} subs={ch['statistics'].get('subscriberCount')} views={ch['statistics'].get('viewCount')} "
        f"videos={len(vids)} madeForKids={ch['status'].get('madeForKids')} country={b.get('country')} lang={b.get('defaultLanguage')} "
        f"trailer={b.get('unsubscribedTrailer')} keywords={b.get('keywords', '')[:80]!r} locs={len(ch.get('localizations', {}))}")
    for p in pls:
        log(f"playlist {p['snippet']['title']!r} items={p['contentDetails']['itemCount']} {p['status']['privacyStatus']}")
    for v in vids:
        s, st, cd = v["snippet"], v["status"], v["contentDetails"]
        desc = s.get("description", "")
        log(json.dumps({
            "id": v["id"], "title": s["title"], "published": s["publishedAt"], "dur": cd["duration"],
            "privacy": st["privacyStatus"], "kids": st.get("madeForKids"), "selfKids": st.get("selfDeclaredMadeForKids"),
            "synthetic": st.get("containsSyntheticMedia"), "embeddable": st.get("embeddable"), "license": st.get("license"),
            "cat": s.get("categoryId"), "lang": s.get("defaultLanguage"), "audioLang": s.get("defaultAudioLanguage"),
            "tags": s.get("tags", []), "locs": len(v.get("localizations", {})),
            "captions": [(c["language"], c.get("trackKind"), c.get("name")) for c in v["captions"]],
            "chapters": "Chapters" in desc and "00:00" in desc, "descLen": len(desc), "desc_head": desc[:160],
            "hashtags": [w for w in desc.split() if w.startswith("#")][:10],
            "stats": v.get("statistics", {}), "topics": v.get("topicDetails", {}).get("topicCategories", []),
        }, ensure_ascii=False))


if __name__ == "__main__":
    main()
