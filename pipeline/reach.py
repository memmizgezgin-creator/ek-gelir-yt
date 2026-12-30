"""Daily thumbnail CTR and retention from the APIs, so thumbnail and title changes are measured, not guessed.

1. YouTube Reporting API, report channel_reach_basic_a1: per video and day, thumbnail impressions and impressions CTR.
   The first run creates the reporting job; YouTube fills about 30 days back and then adds one report a day
   (first reports appear within about 2 days of creating the job).
2. YouTube Analytics API (last 28 days): views, average view duration and average percentage viewed per video,
   and traffic sources of the long videos (shows whether Shorts send anyone: SHORTS_CONTENT_LINKS, RELATED_VIDEO).

Needs the yt-analytics.readonly scope on YT_REFRESH_TOKEN (docs/setup.md). Free, no quota cost worth noting.
Writes radar/reach.json (daily rows, kept 180 days) and docs/reach.md (read by prompts/improve.md);
docs/reach-notes.md (hand-written Ask Studio notes) is appended to it.
"""
from __future__ import annotations

import csv
import io
from datetime import date, datetime, timedelta, timezone

import requests

from common import ROOT, load_json, log, save_json
from stats import secs
from upload import access_token

REP = "https://youtubereporting.googleapis.com/v1"
ANA = "https://youtubeanalytics.googleapis.com/v2/reports"
DATA = "https://www.googleapis.com/youtube/v3"
REPORT_TYPE = "channel_reach_basic_a1"
STORE = ROOT / "radar" / "reach.json"
KEEP_DAYS = 180


def get(h: dict, url: str, **params) -> dict:
    r = requests.get(url, params=params, headers=h, timeout=60)
    if r.status_code == 403 and "insufficient" in r.text.lower():
        raise SystemExit("403 insufficient scope: YT_REFRESH_TOKEN lacks yt-analytics.readonly, redo the OAuth step "
                         "in docs/setup.md")
    r.raise_for_status()
    return r.json()


def reporting_job(h: dict) -> str:
    jobs, page = [], None
    while True:
        j = get(h, f"{REP}/jobs", **({"pageToken": page} if page else {}))
        jobs += j.get("jobs", [])
        page = j.get("nextPageToken")
        if not page:
            break
    for job in jobs:
        if job.get("reportTypeId") == REPORT_TYPE:
            return job["id"]
    r = requests.post(f"{REP}/jobs", headers=h, timeout=60,
                      json={"reportTypeId": REPORT_TYPE, "name": "lost-tool-archive reach"})
    r.raise_for_status()
    log(f"reach: created reporting job {r.json()['id']}; first reports in about 2 days")
    return r.json()["id"]


def fetch_reports(h: dict, job: str, store: dict) -> int:
    """Download every report day not stored yet (newest createTime wins when YouTube regenerated a day)."""
    reports, page = [], None
    while True:
        j = get(h, f"{REP}/jobs/{job}/reports", **({"pageToken": page} if page else {}))
        reports += j.get("reports", [])
        page = j.get("nextPageToken")
        if not page:
            break
    latest: dict[str, dict] = {}
    for rep in reports:
        day = rep["startTime"][:10]
        if day not in latest or rep["createTime"] > latest[day]["createTime"]:
            latest[day] = rep
    added = 0
    for day, rep in sorted(latest.items()):
        if store["days"].get(day, {}).get("created") == rep["createTime"]:
            continue
        r = requests.get(rep["downloadUrl"], headers=h, timeout=120)
        r.raise_for_status()
        rows = list(csv.DictReader(io.StringIO(r.content.decode("utf-8-sig"))))
        vids = {}
        for row in rows:
            imp = int(float(row.get("video_thumbnail_impressions") or 0))
            ctr = float(row.get("video_thumbnail_impressions_ctr") or 0)
            if ctr > 1:          # guard in case the column is ever given in percent
                ctr /= 100
            v = vids.setdefault(row["video_id"], [0, 0.0])
            v[0] += imp
            v[1] += imp * ctr     # clicks
        store["days"][day] = {"created": rep["createTime"],
                              "videos": {k: [v[0], round(v[1], 2)] for k, v in vids.items()}}
        added += 1
    cutoff = str(date.today() - timedelta(days=KEEP_DAYS))
    store["days"] = {d: v for d, v in store["days"].items() if d >= cutoff}
    return added


def analytics(h: dict, start: str, end: str) -> tuple[dict, dict]:
    """Per-video retention for the window, and traffic sources per long video."""
    base = {"ids": "channel==MINE", "startDate": start, "endDate": end}
    j = get(h, ANA, **base, dimensions="video", metrics="views,averageViewDuration,averageViewPercentage",
            sort="-views", maxResults=200)
    ret = {r[0]: {"views": int(r[1]), "avd": int(r[2]), "avp": round(float(r[3]), 1)} for r in j.get("rows", [])}
    return ret, base


def traffic(h: dict, base: dict, vid: str) -> dict:
    j = get(h, ANA, **base, dimensions="insightTrafficSourceType", metrics="views,estimatedMinutesWatched",
            filters=f"video=={vid}", sort="-views")
    # views and average seconds watched per source: the overall average mostly follows the source mix
    return {r[0]: f"{int(r[1])} ({60 * float(r[2]) / max(1, int(r[1])):.0f} s)" for r in j.get("rows", [])}


def video_meta(h: dict, ids: list[str]) -> dict:
    out = {}
    for i in range(0, len(ids), 50):
        j = get(h, f"{DATA}/videos", part="snippet,contentDetails", id=",".join(ids[i:i + 50]))
        for v in j.get("items", []):
            out[v["id"]] = {"title": v["snippet"]["title"], "short": secs(v["contentDetails"]["duration"]) <= 180}
    return out


def ctr_of(days: dict, vid: str, from_day: str, to_day: str) -> tuple[int, float | None]:
    imp = clicks = 0.0
    for d, rec in days.items():
        if from_day <= d <= to_day and vid in rec["videos"]:
            imp += rec["videos"][vid][0]
            clicks += rec["videos"][vid][1]
    return int(imp), (round(100 * clicks / imp, 2) if imp else None)


def pct(x: float | None) -> str:
    return "-" if x is None else f"{x:.2f}%"


def main() -> None:
    h = {"Authorization": f"Bearer {access_token()}"}
    store = load_json(STORE, {"days": {}})
    job = reporting_job(h)
    added = fetch_reports(h, job, store)
    store["job"] = job
    save_json(STORE, store)

    today = datetime.now(timezone.utc).date()
    end = str(today - timedelta(days=1))
    start28 = str(today - timedelta(days=28))
    try:
        ret, base = analytics(h, start28, end)
    except requests.HTTPError as e:
        log(f"reach: analytics query failed ({e}); CTR part still written")
        ret, base = {}, None

    days = store["days"]
    ids = sorted({v for rec in days.values() for v in rec["videos"]} | set(ret))
    meta = video_meta(h, ids) if ids else {}
    last = max(days) if days else None

    md = [f"# Reach: thumbnail CTR and retention, {today}", "",
          "From the YouTube Reporting API (impressions, CTR) and Analytics API (retention, traffic sources). "
          "CTR is clicks / thumbnail impressions, weighted over the window. Data lags about 2 days.", ""]
    if not last:
        md += ["No reach reports yet. The reporting job exists; YouTube delivers the first days within about 2 days.", ""]
    else:
        d7, d14 = str(date.fromisoformat(last) - timedelta(days=6)), str(date.fromisoformat(last) - timedelta(days=13))
        d28 = str(date.fromisoformat(last) - timedelta(days=27))
        rows = []
        for vid in ids:
            i28, c28 = ctr_of(days, vid, d28, last)
            if not i28:
                continue
            i7, c7 = ctr_of(days, vid, d7, last)
            ip, cp = ctr_of(days, vid, d14, str(date.fromisoformat(d7) - timedelta(days=1)))
            rows.append((vid, i28, c28, i7, c7, cp))
        for label, want_short in (("Long videos", False), ("Shorts", True)):
            sel = [r for r in rows if meta.get(r[0], {}).get("short") == want_short]
            md += [f"## {label} (reach days {d28} to {last})", "",
                   "| Impr 28d | CTR 28d | Impr 7d | CTR 7d | CTR prev 7d | Avg % viewed | Avg dur s | Title |",
                   "|---|---|---|---|---|---|---|---|"]
            for vid, i28, c28, i7, c7, cp in sorted(sel, key=lambda r: -r[1]):
                rt = ret.get(vid, {})
                md.append(f"| {i28:,} | {pct(c28)} | {i7:,} | {pct(c7)} | {pct(cp)} | {rt.get('avp', '-')} | "
                          f"{rt.get('avd', '-')} | [{meta.get(vid, {}).get('title', vid)}](https://youtu.be/{vid}) |")
            md.append("")
        longs = [r[0] for r in rows if meta.get(r[0], {}).get("short") is False]
        if longs:
            md += ["## Daily CTR, long videos (last 14 report days)", "",
                   "Use this to see a thumbnail or title change: compare the days before and after it.", ""]
            dlist = sorted(d for d in days if d >= d14)
            md += ["| Day | " + " | ".join(meta[v]["title"][:28] for v in longs) + " |",
                   "|---|" + "---|" * len(longs)]
            for d in dlist:
                cells = []
                for v in longs:
                    imp, clk = days[d]["videos"].get(v, [0, 0])
                    cells.append(f"{100 * clk / imp:.1f}% ({imp})" if imp else "-")
                md.append(f"| {d} | " + " | ".join(cells) + " |")
            md.append("")
        if base and longs:
            md += [f"## Traffic sources of long videos (views, {start28} to {end})", "",
                   "SHORTS_CONTENT_LINKS and RELATED_VIDEO = viewers sent by a Short's related-video link or "
                   "suggestions; END_SCREEN = end cards.", ""]
            for v in longs:
                try:
                    t = traffic(h, base, v)
                except requests.HTTPError as e:
                    t = {"error": str(e)[:80]}
                md.append(f"- {meta[v]['title']}: " + (", ".join(f"{k} {n}" for k, n in t.items()) or "no views"))
            md.append("")
    notes = ROOT / "docs" / "reach-notes.md"   # hand-written Ask Studio notes, kept through the daily rewrite
    if notes.exists():
        md += ["", notes.read_text().strip(), ""]
    (ROOT / "docs" / "reach.md").write_text("\n".join(md))
    log(f"reach: {added} new report days, {len(days)} stored, latest {last}")


if __name__ == "__main__":
    main()
