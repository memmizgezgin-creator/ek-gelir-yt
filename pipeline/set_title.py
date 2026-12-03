"""Update title, description and tags of an already uploaded video from its script front matter
(plus the series part tag and previous/next links, see series.py)."""
import argparse

import requests

from common import OUT, find_script, load_json, log, parse_script, fail
from upload import access_token, description
import series

API = "https://www.googleapis.com/youtube/v3/videos"


def update(vid: str, h: dict | None = None) -> bool:
    up = load_json(OUT / vid / "upload.json")
    if not up:
        fail(f"video {vid} has no upload.json, nothing to update")
    h = h or {"Authorization": f"Bearer {access_token()}"}
    script = parse_script(find_script(vid))
    r = requests.get(API, params={"part": "snippet", "id": up["video_id"]}, headers=h, timeout=30)
    items = r.json().get("items", []) if r.ok else []
    if not items:
        fail(f"video {up['video_id']} not found ({r.status_code})")
    snip = items[0]["snippet"]
    old = (snip.get("title"), snip.get("description"), snip.get("tags"))
    credits = load_json(OUT / vid / "credits.json", [])
    snip["title"] = series.title(vid, script.meta["title"])
    if credits:
        snip["description"] = description(script, credits)
    tags = [t.strip() for t in script.meta.get("tags", "").split(",") if t.strip()]
    if tags:  # search phrases from the script (prompts/script-gen.md), same list upload.py sends
        snip["tags"] = tags
    if (snip["title"], snip.get("description"), snip.get("tags")) == old:
        log(f"{vid}: title, description and tags already current")
        return False
    body = {"id": up["video_id"], "snippet": {k: snip[k] for k in
            ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in snip}}
    r = requests.put(API, params={"part": "snippet"}, json=body, headers=h, timeout=30)
    if not r.ok:
        fail(f"title update failed {r.status_code}: {r.text[:300]}")
    log(f"title set on {up['url']}: {snip['title']}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    update(ap.parse_args().vid)


if __name__ == "__main__":
    main()
