"""Topic queue. `next.py pick` prints id and slug of the next todo topic as
GitHub Actions outputs; `next.py done <id> <url>` marks it done (or "rendered" when there is no
YouTube url, so it is picked again once uploads work)."""
from __future__ import annotations

import os
import sys
from datetime import date

from common import ROOT, TOPICS, load_json, save_json, fail


def main() -> None:
    data = load_json(TOPICS)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pick"
    if cmd == "pick":
        forced = os.environ.get("FORCE_ID", "").strip()
        # "rendered" = produced but never uploaded (YouTube not connected yet): redo it first
        todo = [t for t in data["topics"] if t["status"] == "todo" and not t.get("hold")]
        # Alternate: a radar-proven topic (group R, demand seen on other channels) every other episode,
        # the core series (group A) in between. Within a group, the list order counts.
        done = sorted((t for t in data["topics"] if t["status"] == "done"), key=lambda t: t.get("date", ""))
        last_r = bool(done) and done[-1].get("group") == "R"
        radar = [t for t in todo if t.get("group") == "R"]
        core = [t for t in todo if t.get("group") != "R"]
        todo = (core + radar) if last_r or not radar else (radar + core)
        # Series parts first, in watch order (config/series.json), so a series is finished within about a week.
        order = [v for s in load_json(ROOT / "config" / "series.json", {"series": []})["series"] for v in s["episodes"]]
        in_series = sorted((t for t in todo if t["id"] in order), key=lambda t: order.index(t["id"]))
        todo = in_series + [t for t in todo if t["id"] not in order]
        pool = [t for t in data["topics"] if t["id"] == forced] if forced else (
            [t for t in data["topics"] if t["status"] == "rendered"] + todo)
        if not pool:
            fail("no todo topic left in topics.json")
        t = pool[0]
        lines = [f"id={t['id']}", f"slug={t['slug']}", f"title={t['title']}"]
        print("\n".join(lines))
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                f.write("\n".join(lines) + "\n")
    elif cmd == "done":
        vid, url = sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ""
        for t in data["topics"]:
            if t["id"] == vid:
                t.update(status="done" if url else "rendered", date=str(date.today()), url=url)
        save_json(TOPICS, data)
    else:
        fail(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
