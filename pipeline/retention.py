"""Audience retention curves of the published long videos, matched to script sections and sentences.

YouTube Analytics API, dimension elapsedVideoTimeRatio (100 points per video), metrics audienceWatchRatio
(share of viewers still watching at that point, can exceed 1 with rewatches) and relativeRetentionPerformance
(0..1, how this video holds viewers compared with all YouTube videos of similar length).
Each point is mapped to seconds with the real video length (Data API) and then to the section and sentence of
out/<id>/timeline.json, so a drop can be read against the words spoken at that moment.

Needs YT_REFRESH_TOKEN with yt-analytics.readonly (same as reach.py). Free.
Writes radar/retention.json (raw curves) and docs/retention.md (report: biggest drops, per-section loss,
opening loss, comparison across videos).
"""
from __future__ import annotations

import sys
from datetime import date, timedelta

from common import ROOT, load_json, log, save_json
from reach import ANA, DATA, get
from stats import secs
from upload import access_token

STORE = ROOT / "radar" / "retention.json"
REPORT = ROOT / "docs" / "retention.md"
START = "2025-01-01"


def long_videos() -> list[tuple[str, str]]:
    out = []
    for up in sorted((ROOT / "out").glob("*/upload.json")):
        j = load_json(up, {})
        if j.get("video_id") and (up.parent / "timeline.json").exists():
            out.append((up.parent.name, j["video_id"]))
    return out


def curve(h: dict, vid: str, end: str, audience: str | None = None) -> list[tuple[float, float, float]]:
    filt = f"video=={vid}" + (f";audienceType=={audience}" if audience else "")
    j = get(h, ANA, ids="channel==MINE", startDate=START, endDate=end, dimensions="elapsedVideoTimeRatio",
            metrics="audienceWatchRatio,relativeRetentionPerformance", filters=filt, sort="elapsedVideoTimeRatio")
    return [(float(r[0]), float(r[1]), float(r[2])) for r in j.get("rows", [])]


def at(points: list, t: float) -> float | None:
    """Watch ratio at second t (linear between points)."""
    if not points:
        return None
    if t <= points[0][0]:
        return points[0][1]
    for (t0, w0), (t1, w1) in zip(points, points[1:]):
        if t0 <= t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0 or 1)
    return points[-1][1]


def sentence_at(tl: dict, t: float) -> dict | None:
    best = None
    for s in tl.get("sentences", []):
        if s["start"] <= t + 0.5:
            best = s
        else:
            break
    return best


def fmt(t: float) -> str:
    return f"{int(t // 60)}:{int(t % 60):02d}"


def analyse(vid_id: str, meta: dict, rows: list, tl: dict) -> dict:
    dur = meta["duration"]
    pts = [(r[0] * dur, r[1]) for r in rows]
    rel = [r[2] for r in rows]
    # drops between consecutive points (1% of length each), ignoring the very first point
    drops = []
    for (t0, w0), (t1, w1) in zip(pts[1:], pts[2:]):
        d = w0 - w1
        s = sentence_at(tl, t0)
        drops.append({"t0": round(t0, 1), "t1": round(t1, 1), "drop": round(d, 4),
                      "per_min": round(d / ((t1 - t0) / 60 or 1), 4),
                      "section": s["section"] if s else None, "text": s["text"] if s else ""})
    sections = []
    for sec in tl.get("sections", []):
        a, b = at(pts, sec["start"]), at(pts, sec["end"])
        if a is None or b is None or sec["start"] >= dur:
            continue
        mins = max((min(sec["end"], dur) - sec["start"]) / 60, 0.01)
        sections.append({"index": sec["index"], "title": sec["title"], "start": round(sec["start"], 1),
                         "end": round(sec["end"], 1), "w_start": round(a, 3), "w_end": round(b, 3),
                         "loss": round(a - b, 3), "loss_per_min": round((a - b) / mins, 4),
                         "rel_loss": round((a - b) / a, 3) if a else None})
    marks = {m: at(pts, m) for m in (5, 10, 15, 30, 60, 90, 120, 180, 300, 600)}
    return {"id": vid_id, "video": meta["vid"], "title": meta["title"], "duration": dur,
            "timeline_duration": tl.get("duration"), "points": [[round(t, 1), round(w, 4)] for t, w in pts],
            "relative": rel, "marks": marks, "sections": sections,
            "top_drops": sorted(drops, key=lambda d: -d["drop"])[:8],
            "rel_mean": round(sum(rel) / len(rel), 3) if rel else None,
            "rel_first10": round(sum(rel[:10]) / len(rel[:10]), 3) if rel else None,
            "rel_last50": round(sum(rel[50:]) / len(rel[50:]), 3) if rel[50:] else None}


def report(res: list[dict], end: str) -> str:
    L = [f"# Audience retention by section, data to {end}", "",
         "From YouTube Analytics (elapsedVideoTimeRatio, 100 points per video, lifetime). "
         "Watch ratio = share of starting viewers still watching (rewatches can push it over 100%). "
         "Relative = YouTube's own score against videos of similar length (0.5 = typical). "
         "Seconds are mapped to out/<id>/timeline.json, so each drop shows the sentence spoken at that moment.", "",
         "## Overview", "",
         "| Video | Len | 0:15 | 0:30 | 1:00 | 2:00 | 5:00 | 10:00 | Rel first 10% | Rel mean | Rel 2nd half |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    p = lambda x: "-" if x is None else f"{100 * x:.0f}%"
    for r in res:
        m = r["marks"]
        L.append(f"| {r['id']} [{r['title'][:48]}](https://youtu.be/{r['video']}) | {fmt(r['duration'])} | "
                 f"{p(m[15])} | {p(m[30])} | {p(m[60])} | {p(m[120])} | {p(m[300])} | "
                 f"{p(m[600] if r['duration'] > 600 else None)} | {r['rel_first10']} | {r['rel_mean']} | "
                 f"{r['rel_last50']} |")
    for r in res:
        L += ["", f"## {r['id']}: {r['title']}", "",
              f"Video {fmt(r['duration'])}, narration timeline {fmt(r['timeline_duration'] or 0)}.", "",
              "| # | Section | Start | Watch at start | Watch at end | Loss | Loss/min | Share of section start lost |",
              "|---|---|---|---|---|---|---|---|"]
        for s in r["sections"]:
            L.append(f"| {s['index']} | {s['title']} | {fmt(s['start'])} | {p(s['w_start'])} | {p(s['w_end'])} | "
                     f"{100 * s['loss']:.1f} pt | {100 * s['loss_per_min']:.1f} pt | "
                     f"{'-' if s['rel_loss'] is None else f'{100 * s['rel_loss']:.0f}%'} |")
        L += ["", "Biggest single drops (1% of length each, first point skipped):", ""]
        for d in r["top_drops"][:6]:
            L.append(f"- {fmt(d['t0'])}-{fmt(d['t1'])}: -{100 * d['drop']:.1f} pt (section {d['section']}): "
                     f"\"{d['text'][:140]}\"")
    return "\n".join(L) + "\n"


def main() -> None:
    h = {"Authorization": f"Bearer {access_token()}"}
    end = (date.today() - timedelta(days=1)).isoformat()
    vids = long_videos()
    meta = {}
    ids = [v for _, v in vids]
    for i in range(0, len(ids), 50):
        j = get(h, f"{DATA}/videos", part="snippet,contentDetails", id=",".join(ids[i:i + 50]))
        for v in j.get("items", []):
            meta[v["id"]] = {"vid": v["id"], "title": v["snippet"]["title"],
                             "duration": secs(v["contentDetails"]["duration"])}
    res, raw = [], {}
    for vid_id, vid in vids:
        if vid not in meta:
            log(f"retention: {vid_id} {vid} not found")
            continue
        try:
            rows = curve(h, vid, end)
        except Exception as e:  # noqa: BLE001
            log(f"retention: {vid_id} query failed ({e})")
            continue
        if len(rows) < 20:
            log(f"retention: {vid_id} only {len(rows)} points, skipped (too few views yet)")
            continue
        tl = load_json(ROOT / "out" / vid_id / "timeline.json", {})
        a = analyse(vid_id, meta[vid], rows, tl)
        res.append(a)
        raw[vid_id] = a
        log(f"retention: {vid_id} {len(rows)} points, 0:30 {a['marks'][30]}, rel mean {a['rel_mean']}")
    if not res:
        sys.exit("retention: no curves returned")
    save_json(STORE, {"end": end, "videos": raw})
    REPORT.write_text(report(res, end))
    log(f"retention: wrote {REPORT}")


if __name__ == "__main__":
    main()
