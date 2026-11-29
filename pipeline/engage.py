"""Post the episode's comment question as the channel's own first comment (once per upload).

The API can post a comment but cannot pin it; the description carries the same question at the top.
"""
import argparse

import requests

from common import OUT, find_script, load_json, log, parse_script, save_json, fail
from upload import access_token

API = "https://www.googleapis.com/youtube/v3"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    vid = ap.parse_args().vid
    up = load_json(OUT / vid / "upload.json") or fail(f"{vid}: no upload.json")
    q = parse_script(find_script(vid)).meta.get("comment_question")
    if not q:
        log(f"{vid}: no comment_question, nothing to post")
        return
    if up.get("comment_video") == up["video_id"]:
        log(f"{vid}: question already posted")
        return
    opts = parse_script(find_script(vid)).meta.get("comment_options", "")
    sides = [s.strip() for s in opts.split("|") if s.strip()]
    text = q + (f"\n\nReply with {sides[0]} or {sides[1]}, and tell us why." if len(sides) == 2 else "\n\nTell us why below.")
    r = requests.post(f"{API}/commentThreads", params={"part": "snippet"}, timeout=30,
                      headers={"Authorization": f"Bearer {access_token()}"},
                      json={"snippet": {"videoId": up["video_id"], "topLevelComment": {"snippet": {"textOriginal": text}}}})
    if not r.ok:
        fail(f"comment failed {r.status_code}: {r.text[:300]}")
    up["comment_id"], up["comment_video"] = r.json()["id"], up["video_id"]
    save_json(OUT / vid / "upload.json", up)
    log(f"{vid}: question posted as comment {up['comment_id']}")


if __name__ == "__main__":
    main()
