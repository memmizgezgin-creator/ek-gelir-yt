"""Channel settings through the YouTube Data API (idempotent, safe to rerun).

- branding: description, keywords, country, default language, trailer for non-subscribers
- localized channel description (config/channel-localizations.json)
- banner (2560x1440, patent drawing + title, text inside the 1546x423 safe area)
- watermark (subscribe button image on every video)
- playlists per topic group, and every uploaded video in its group's playlist
Playlist ids are kept in config/playlists.json so upload.py can add new videos.
"""
from __future__ import annotations

import io
import json

import requests
from PIL import Image, ImageDraw, ImageFont

from common import OUT, ROOT, load_json, log, save_json
from upload import access_token

API = "https://www.googleapis.com/youtube/v3"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PAPER, INK, ACCENT = (24, 21, 18), (236, 226, 205), (214, 120, 52)


def banner(drawing: Image.Image | None) -> bytes:
    W, H = 2560, 1440
    img = Image.new("RGB", (W, H), PAPER)
    if drawing is not None:
        d = drawing.copy()
        d.thumbnail((W, H * 2))
        alpha = d.getchannel("A").point(lambda a: int(a * 0.35))
        layer = Image.new("RGBA", d.size, INK + (0,))
        layer.putalpha(alpha)
        img.paste(layer, ((W - d.width) // 2 + 420, (H - d.height) // 2), layer)
    dr = ImageDraw.Draw(img)
    t1, t2 = ImageFont.truetype(BOLD, 120), ImageFont.truetype(SANS, 38)
    title, sub = "LOST TOOL ARCHIVE", "The forgotten history of cutting tools and the machines that built industry"
    y = H // 2 - 110
    dr.text(((W - dr.textlength(title, font=t1)) / 2, y), title, font=t1, fill=INK)
    dr.line([(W / 2 - 300, y + 165), (W / 2 + 300, y + 165)], fill=ACCENT, width=5)
    dr.text(((W - dr.textlength(sub, font=t2)) / 2, y + 190), sub, font=t2, fill=INK)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=92)
    return buf.getvalue()


def watermark() -> bytes:
    img = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([10, 10, 290, 290], fill=PAPER + (235,), outline=ACCENT + (255,), width=10)
    f = ImageFont.truetype(BOLD, 96)
    d.text(((300 - d.textlength("LTA", font=f)) / 2, 92), "LTA", font=f, fill=INK + (255,))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def drawing_layer():
    try:
        from images import UA
        from poster import clean, info
        s = requests.Session()
        s.headers["User-Agent"] = UA
        items = json.loads((ROOT / "posters" / "list.json").read_text())
        pick = next((i for i in items if "lathe" in i["title"].lower()), items[0])
        ii = info(s, pick["file"])
        raw = Image.open(io.BytesIO(s.get(ii["url"], timeout=120).content)).convert("RGB")
        return clean(raw)
    except Exception as e:  # banner still works without the drawing
        log(f"banner: no drawing ({e})")
        return None


def main() -> None:
    cfg = load_json(ROOT / "config" / "channel.json")
    locs = load_json(ROOT / "config" / "channel-localizations.json", {})
    h = {"Authorization": f"Bearer {access_token()}"}
    ch = requests.get(f"{API}/channels", params={"part": "snippet,brandingSettings,localizations", "mine": "true"},
                      headers=h, timeout=30).json()["items"][0]
    cid = ch["id"]

    # banner
    r = requests.post(f"{UPLOAD}/channelBanners/insert", params={"uploadType": "media"},
                      headers={**h, "Content-Type": "image/jpeg"}, data=banner(drawing_layer()), timeout=120)
    banner_url = r.json().get("url") if r.ok else None
    log(f"banner upload: HTTP {r.status_code} {'' if r.ok else r.text[:200]}")

    trailer = load_json(OUT / cfg["trailer"] / "upload.json", {}).get("video_id")
    bs = ch.get("brandingSettings", {})
    bs.setdefault("channel", {}).update({"description": cfg["description"], "keywords": cfg["keywords"],
                                         "country": cfg["country"], "defaultLanguage": cfg["defaultLanguage"]})
    if trailer:
        bs["channel"]["unsubscribedTrailer"] = trailer
    if banner_url:
        bs.setdefault("image", {})["bannerExternalUrl"] = banner_url
    r = requests.put(f"{API}/channels", params={"part": "brandingSettings"}, json={"id": cid, "brandingSettings": bs},
                     headers=h, timeout=30)
    log(f"channel branding: HTTP {r.status_code} {'' if r.ok else r.text[:300]}")
    if locs:
        loc = {k: {"title": ch["snippet"]["title"], "description": v["description"][:1000]}
               for k, v in locs.items() if v.get("description")}
        r = requests.put(f"{API}/channels", params={"part": "localizations"}, json={"id": cid, "localizations": loc},
                         headers=h, timeout=30)
        log(f"channel localizations ({len(loc)}): HTTP {r.status_code} {'' if r.ok else r.text[:300]}")

    # watermark
    boundary = "ltaboundary"
    meta = json.dumps({"timing": {"type": "offsetFromEnd", "offsetMs": 60000, "durationMs": 60000},
                       "position": {"type": "corner", "cornerPosition": "bottomRight"}})
    payload = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n"
               f"--{boundary}\r\nContent-Type: image/png\r\n\r\n").encode() + watermark() + f"\r\n--{boundary}--".encode()
    r = requests.post(f"{UPLOAD}/watermarks/set", params={"channelId": cid, "uploadType": "multipart"},
                      headers={**h, "Content-Type": f"multipart/related; boundary={boundary}"}, data=payload, timeout=60)
    log(f"watermark: HTTP {r.status_code} {'' if r.ok else r.text[:200]}")

    # playlists
    pl_file = ROOT / "config" / "playlists.json"
    pls = load_json(pl_file, {})
    for grp, p in cfg["playlists"].items():
        loc = {k: v["playlists"][grp] for k, v in locs.items() if grp in v.get("playlists", {})}
        snippet = {"title": p["title"], "description": p["description"], "defaultLanguage": "en"}
        if grp in pls:
            body = {"id": pls[grp], "snippet": snippet, "status": {"privacyStatus": "public"}}
            if loc:
                body["localizations"] = loc
            r = requests.put(f"{API}/playlists", params={"part": "snippet,status" + (",localizations" if loc else "")},
                             json=body, headers=h, timeout=30)
        else:
            body = {"snippet": snippet, "status": {"privacyStatus": "public"}}
            if loc:
                body["localizations"] = loc
            r = requests.post(f"{API}/playlists", params={"part": "snippet,status" + (",localizations" if loc else "")},
                              json=body, headers=h, timeout=30)
            if r.ok:
                pls[grp] = r.json()["id"]
        log(f"playlist {grp}: HTTP {r.status_code} {'' if r.ok else r.text[:200]}")
    save_json(pl_file, pls)

    topics = load_json(ROOT / "topics.json")["topics"]
    for t in topics:
        up = load_json(OUT / t["id"] / "upload.json", {})
        if up.get("video_id") and t.get("group") in pls:
            add_to_playlist(h, pls[t["group"]], up["video_id"])


def add_to_playlist(h, playlist_id: str, video_id: str) -> None:
    have = requests.get(f"{API}/playlistItems", params={"part": "contentDetails", "playlistId": playlist_id,
                        "maxResults": 50}, headers=h, timeout=30).json().get("items", [])
    if any(i["contentDetails"]["videoId"] == video_id for i in have):
        return
    r = requests.post(f"{API}/playlistItems", params={"part": "snippet"}, headers=h, timeout=30,
                      json={"snippet": {"playlistId": playlist_id, "resourceId": {"kind": "youtube#video", "videoId": video_id}}})
    log(f"playlist add {video_id}: HTTP {r.status_code}")


if __name__ == "__main__":
    main()
