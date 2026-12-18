"""Topic queue. `next.py pick` prints id and slug of the next todo topic as
GitHub Actions outputs; `next.py done <id> <url>` marks it done (or "rendered" when there is no
YouTube url, so it is picked again once uploads work); `next.py failed <id>` records a failed run.

A failed topic no longer blocks the queue (2026-12-15: 003 failed 7 days in a row and every day was lost). It is
skipped for the rest of that UTC day, so a later run the same day builds another topic, and after MAX_FAILS
failures it is parked until someone fixes it and deletes "fails" from topics.json. A manual run with an id still
builds it."""
from __future__ import annotations

import os
import sys
from datetime import date, datetime, timezone

from common import ROOT, TOPICS, load_json, save_json, fail

MAX_FAILS = int(os.environ.get("MAX_FAILS", "2"))


def blocked(t: dict) -> bool:
    """Failed today (UTC) or failed MAX_FAILS times: let another topic go first."""
    return t.get("fails", 0) >= MAX_FAILS or t.get("last_fail") == str(datetime.now(timezone.utc).date())


def main() -> None:
    data = load_json(TOPICS)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pick"
    if cmd == "pick":
        forced = os.environ.get("FORCE_ID", "").strip()
        # "rendered" = produced but never uploaded (YouTube not connected yet): redo it first
        todo = [t for t in data["topics"] if t["status"] == "todo" and not t.get("hold") and not blocked(t)]
        # Alternate: a radar-proven topic (group R, demand seen on other channels) every other episode,
        # the core series (group A) in between. Within a group, the list order counts.
        done = sorted((t for t in data["topics"] if t["status"] == "done"), key=lambda t: t.get("date", ""))
        last_r = bool(done) and done[-1].get("group") == "R"
        radar = [t for t in todo if t.get("group") == "R"]
        core = [t for t in todo if t.get("group") != "R"]
        todo = (core + radar) if last_r or not radar else (radar + core)
        # Series parts first, in watch order (config/series.json), so a series is finished within about a week.
        order = [v for s in load_json(ROOT / "config" / "series.json", {"series": []})["series"] for v in s["episodes"]]
        # Channel concept (Murat 2026-12-13): untold history of inventions, engineering and technology.
        # Target mix of the categorized "N" topics; a topic whose script already exists (earlier run) goes first.
        # Mix follows the concept split (Murat 2026-12-15): machining, metals and measurement ("precision") are 10 percent,
        # not the lead; the riddle title and the explainer skeleton apply to every category. Old "metal" episodes count
        # as precision.
        mix = {"forgotten": .25, "disaster": .20, "espionage": .15, "war": .15, "fortune": .15, "precision": .10}
        def cat(t):
            return "precision" if t.get("cat") == "metal" else t.get("cat")
        have = [t for t in data["topics"] if t.get("cat") and t["status"] == "done"]
        queued = [t for t in todo if t.get("cat")]
        def deficit(c):
            return mix.get(c, 0) * (len(have) + 1) - sum(1 for t in have if cat(t) == c)
        # "pin": N (Murat 2026-12-18) fixes the order among queued topics, 1 first; "priority": true (Murat 2026-12-18) jumps the mix: topics built on what already holds viewers go first
        queued.sort(key=lambda t: (t.get("pin", 99), not t.get("priority"), -deficit(cat(t)), t.get("rank", 99), t["id"]))
        def has_script(t):
            return any(not f.name.endswith("-check.md") for f in (ROOT / "scripts").glob(f"{t['id']}-*.md"))
        started = [t for t in todo if not t.get("cat") and has_script(t)]
        if queued or started:
            todo = started + queued + [t for t in todo if t not in started and t not in queued]
        else:
            in_series = sorted((t for t in todo if t["id"] in order), key=lambda t: order.index(t["id"]))
            todo = in_series + [t for t in todo if t["id"] not in order]
        pool = [t for t in data["topics"] if t["id"] == forced] if forced else (
            [t for t in data["topics"] if t["status"] == "rendered" and not blocked(t)] + todo)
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
                t.pop("fails", None)
                t.pop("last_fail", None)
        save_json(TOPICS, data)
    elif cmd == "failed":
        vid = sys.argv[2]
        for t in data["topics"]:
            if t["id"] == vid:
                t["fails"] = t.get("fails", 0) + 1
                t["last_fail"] = str(datetime.now(timezone.utc).date())
                print(f"{vid}: failed {t['fails']} time(s)" + (", parked until fixed" if t["fails"] >= MAX_FAILS else ""))
        save_json(TOPICS, data)
    else:
        fail(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
