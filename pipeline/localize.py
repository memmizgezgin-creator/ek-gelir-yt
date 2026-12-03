"""Localized titles and descriptions (YouTube 'localizations') for viewers of the automatic dubs.

localize.py <id>   reads out/<id>/localizations.json {lang: {title, summary}} and sets them on the
uploaded video. The localized description = translated summary + the English description below
it (chapters, sources and the image and music credits stay complete).
"""
import argparse

import requests

from common import OUT, find_script, load_json, log, parse_script, fail
from upload import access_token, description
import series

API = "https://www.googleapis.com/youtube/v3/videos"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    vid = ap.parse_args().vid
    up = load_json(OUT / vid / "upload.json") or fail(f"{vid}: no upload.json")
    loc = load_json(OUT / vid / "localizations.json") or fail(f"{vid}: no localizations.json")
    script = parse_script(find_script(vid))
    credits = load_json(OUT / vid / "credits.json", [])
    english = description(script, credits)
    rest = english.split("\n", 1)[1] if "\n" in english else ""
    h = {"Authorization": f"Bearer {access_token()}"}
    items = requests.get(API, params={"part": "snippet,localizations", "id": up["video_id"]}, headers=h, timeout=30).json().get("items")
    if not items:
        fail(f"{vid}: video not found")
    snip = items[0]["snippet"]
    snip["defaultLanguage"] = "en"
    locs = {lang: {"title": series.title_part(vid, v["title"]), "description": (v["summary"] + "\n" + rest)[:4900]}
            for lang, v in loc.items() if v.get("title") and v.get("summary")}
    body = {"id": up["video_id"],
            "snippet": {k: snip[k] for k in ("title", "description", "tags", "categoryId", "defaultLanguage",
                                             "defaultAudioLanguage") if k in snip},
            "localizations": locs}
    r = requests.put(API, params={"part": "snippet,localizations"}, json=body, headers=h, timeout=30)
    if not r.ok:
        fail(f"localizations failed {r.status_code}: {r.text[:300]}")
    log(f"{vid}: localized title and description in {len(locs)} languages: {', '.join(sorted(locs))}")


if __name__ == "__main__":
    main()
