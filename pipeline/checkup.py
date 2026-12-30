"""Finds what holds the channel back without anyone asking: weak published videos and a stuck pipeline.

python checkup.py          -> (GitHub Actions, reach.yml, after reach.py) writes radar/checkup.json and docs/checkup.md
python checkup.py all      -> same, but also raises findings for videos older than RECENT_DAYS (manual look back)
python checkup.py new      -> prints the findings nobody has been told about yet (no token needed)
python checkup.py ack      -> marks the findings of the last report as told (radar/checkup-seen.json)

Per published long video, compared with the median of the other long videos: share still watching at 0:30 (with the
second and sentence of the biggest drop), sections that lose a big share, seconds watched per traffic source, CTR and
impressions of the first 7 days. Pipeline: publishing, Shorts queue, parked topics, failed workflow runs, stale data.
A video with fewer than MIN_AGE_DAYS since publishing or MIN_VIEWS views gets no verdict.
"""
from __future__ import annotations

import os
import sys
from datetime import date, datetime, timedelta, timezone
from statistics import median

from common import ROOT, load_json, save_json

STORE = ROOT / "radar" / "checkup.json"
SEEN = ROOT / "radar" / "checkup-seen.json"
REPORT = ROOT / "docs" / "checkup.md"

MIN_AGE_DAYS = 3        # Analytics lags about 2 days
MIN_VIEWS = 100
MIN_IMPR = 500          # for a CTR verdict
MIN_SOURCE_VIEWS = 50   # for a traffic source verdict
MIN_PEERS = 3
RECENT_DAYS = 21
GAP_030 = 0.10          # 0:30 this far under the median
SECTION_LOSS = 0.30     # a middle section losing this share of the viewers who reached it
SOURCE_RATIO = 0.6
CTR_RATIO = 0.75
IMPR_RATIO = 0.4
WORKFLOWS = ("produce", "publish", "shorts-make", "shorts-post", "reach", "retention", "engage")


def when(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def fmt(t: float) -> str:
    return f"{int(t // 60)}:{int(t % 60):02d}"


def peers(values: dict, me: str) -> float | None:
    other = [v for k, v in values.items() if k != me and v is not None]
    return median(other) if len(other) >= MIN_PEERS else None


def first_week(days: dict, vid: str, published: date) -> int | None:
    """Impressions of the first 7 days, only when all 7 report days have arrived."""
    with_data = [d for d, r in days.items() if r["videos"]]
    week = [str(published + timedelta(days=i)) for i in range(7)]
    if not with_data or week[0] < min(with_data) or any(d not in days for d in week):
        return None
    return sum(days[d]["videos"].get(vid, [0, 0])[0] for d in week)


def judge_videos(videos: dict, days: dict, now: datetime, look_back: bool) -> list[dict]:
    """videos: id -> {title, published, views, w30, drop, sections, sources, impr, ctr, week1}."""
    ready = {k: v for k, v in videos.items() if v["age"] >= MIN_AGE_DAYS and v["views"] >= MIN_VIEWS}
    w30 = {k: v["w30"] for k, v in ready.items()}
    ctr = {k: v["ctr"] for k, v in ready.items() if v["impr"] >= MIN_IMPR}
    week1 = {k: v["week1"] for k, v in ready.items()}
    out = []
    for k, v in ready.items():
        if not look_back and v["age"] > RECENT_DAYS:
            continue
        head = f"{k} \"{v['title']}\""
        med = peers(w30, k)
        d = v.get("drop")
        if med is not None and v["w30"] is not None and v["w30"] < med - GAP_030:
            text = f"{head}: 0:30'da kalan izleyici %{100 * v['w30']:.0f} (diğer videoların ortancası %{100 * med:.0f})."
            if d:
                text += (f" En büyük düşüş {fmt(d['t0'])}-{fmt(d['t1'])}, -{100 * d['drop']:.0f} puan, "
                         f"o anki cümle: \"{d['text']}\"")
            out.append({"key": f"{k}:hook", "video": k, "kind": "hook", "text": text})
        for s in v.get("sections", [])[1:-1]:          # the hook is judged above, the outro always drops
            if s["rel_loss"] is not None and s["rel_loss"] >= SECTION_LOSS and s["w_start"] >= 0.15:
                out.append({"key": f"{k}:section{s['index']}", "video": k, "kind": "section",
                            "text": f"{head}: \"{s['title']}\" bölümünde ({fmt(s['start'])}) oraya gelen izleyicide "
                                    f"kayıp %{100 * s['rel_loss']:.0f}."})
        for src, (views, sec) in v.get("sources", {}).items():
            if views < MIN_SOURCE_VIEWS:
                continue
            base = peers({o: r["sources"][src][1] for o, r in ready.items()
                          if r.get("sources", {}).get(src, (0, 0))[0] >= MIN_SOURCE_VIEWS}, k)
            if base and sec < SOURCE_RATIO * base:
                out.append({"key": f"{k}:source:{src}", "video": k, "kind": "source",
                            "text": f"{head}: {src} trafiği ortalama {sec:.0f} sn izliyor (diğer videolarda "
                                    f"{base:.0f} sn, {views} izlenme)."})
        med = peers(ctr, k)
        if k in ctr and med and v["ctr"] < CTR_RATIO * med:
            out.append({"key": f"{k}:ctr", "video": k, "kind": "ctr",
                        "text": f"{head}: CTR %{v['ctr']:.2f} ({v['impr']} gösterim), diğerlerinin ortancası %{med:.2f}."})
        med = peers(week1, k)
        if v["week1"] is not None and med and v["week1"] < IMPR_RATIO * med:
            out.append({"key": f"{k}:impressions", "video": k, "kind": "impressions",
                        "text": f"{head}: ilk 7 günde {v['week1']} gösterim (diğerlerinin ortancası {med:.0f})."})
    return out


def target(days: dict, ids: set[str]) -> dict:
    """The goal number (Murat 2026-12-30: long video CTR above 6%): weighted CTR and impressions, last 7 vs previous 7."""
    if not days:
        return {}
    last = date.fromisoformat(max(days))
    out = {"goal": 6.0, "last_day": str(last)}
    for name, a in (("last7", 0), ("prev7", 7)):
        imp = clicks = 0.0
        for i in range(a, a + 7):
            for vid, x in days.get(str(last - timedelta(days=i)), {}).get("videos", {}).items():
                if vid in ids:
                    imp += x[0]
                    clicks += x[1]
        out[name] = {"impressions": int(imp), "ctr": round(100 * clicks / imp, 2) if imp else None}
    return out


def judge_channel(days: dict) -> list[dict]:
    if len(days) < 14:
        return []
    last = date.fromisoformat(max(days))

    def total(a: int, b: int) -> float:
        return sum(x[0] for i in range(a, b) for x in days.get(str(last - timedelta(days=i)), {}).get("videos", {}).values())

    cur, prev = total(0, 7), total(7, 14)
    if prev >= 1000 and cur < 0.6 * prev:
        y, w, _ = last.isocalendar()
        return [{"key": f"channel:impressions:{y}-{w}", "kind": "channel",
                 "text": f"Kanal gösterimi düştü: son 7 günde {cur:.0f}, önceki 7 günde {prev:.0f}."}]
    return []


def judge_pipeline(uploads: dict, status: dict, queue: list, topics: list, runs: list, days: dict,
                   now: datetime) -> list[dict]:
    out = []
    times = {k: when(u["publish_at"]) for k, u in uploads.items() if u.get("publish_at")}
    for k, t in times.items():
        if t < now - timedelta(hours=3) and status.get(k) not in (None, "public"):
            out.append({"key": f"stall:notpublic:{k}", "kind": "stall",
                        "text": f"{k} {t:%d.%m %H:%M} UTC'de yayınlanmalıydı, hâlâ {status[k]}."})
    past = [t for t in times.values() if t <= now]
    if past and not any(t > now for t in times.values()) and now - max(past) > timedelta(hours=48):
        out.append({"key": f"stall:noqueue:{max(past).date()}", "kind": "stall",
                    "text": f"Sırada planlanmış video yok; son yayın {max(past):%d.%m}. Üretim takılmış olabilir."})
    waiting = [q for q in queue if q.get("status") == "pending" and q["id"] in times
               and times[q["id"]] < now - timedelta(hours=48) and status.get(q["id"]) in (None, "public")]
    posted = [when(q["posted_at"]) for q in queue if q.get("posted_at")]
    if waiting and (not posted or now - max(posted) > timedelta(hours=48)):
        since = max(posted).date() if posted else "never"
        out.append({"key": f"stall:shorts:{since}", "kind": "stall",
                    "text": f"Shorts kuyruğu takıldı: {len(waiting)} Short bekliyor, son paylaşım {since}."})
    for t in topics:
        if t.get("status") == "todo" and not t.get("hold") and t.get("fails", 0) >= 2:
            out.append({"key": f"stall:parked:{t['id']}", "kind": "stall",
                        "text": f"{t['id']} konusu {t['fails']} kez hata verip kenara alındı."})
    latest: dict[str, dict] = {}
    for r in runs:                                      # newest first
        if r["name"] in WORKFLOWS and r["conclusion"] in ("success", "failure", "timed_out"):
            latest.setdefault(r["name"], r)
    for name, r in latest.items():
        if r["conclusion"] != "success" and now - when(r["created_at"]) < timedelta(days=4):
            out.append({"key": f"stall:run:{r['id']}", "kind": "stall",
                        "text": f"{name} işinin son koşusu hata verdi: {r['html_url']}"})
    if days and (now.date() - date.fromisoformat(max(days))).days > 5:
        out.append({"key": f"stall:reach:{max(days)}", "kind": "stall",
                    "text": f"CTR verisi güncellenmiyor, son gün {max(days)}."})
    return out


def collect(now: datetime) -> tuple[dict, dict, dict, list]:
    """Everything that needs the YouTube token or GitHub: per video numbers, uploads, privacy status, workflow runs."""
    import requests

    from reach import ANA, DATA, ctr_of, get
    from retention import START, analyse, curve
    from stats import secs
    from upload import access_token

    h = {"Authorization": f"Bearer {access_token()}"}
    uploads = {p.parent.name: load_json(p, {}) for p in sorted((ROOT / "out").glob("*/upload.json"))}
    uploads = {k: u for k, u in uploads.items() if u.get("video_id")}
    ids = [u["video_id"] for u in uploads.values()]
    meta = {}
    for i in range(0, len(ids), 50):
        for v in get(h, f"{DATA}/videos", part="snippet,contentDetails,status,statistics",
                     id=",".join(ids[i:i + 50])).get("items", []):
            meta[v["id"]] = v
    status = {k: meta.get(u["video_id"], {}).get("status", {}).get("privacyStatus", "missing")
              for k, u in uploads.items()}
    days = load_json(ROOT / "radar" / "reach.json", {"days": {}})["days"]
    end = (now.date() - timedelta(days=1)).isoformat()
    videos = {}
    for k, u in uploads.items():
        m = meta.get(u["video_id"])
        if not m or status[k] != "public":
            continue
        vid = u["video_id"]
        published = when(u.get("publish_at") or m["snippet"]["publishedAt"])
        v = {"title": m["snippet"]["title"], "published": str(published.date()), "age": (now - published).days,
             "id": vid, "views": int(m.get("statistics", {}).get("viewCount", 0)), "w30": None, "drop": None, "sections": [],
             "sources": {}}
        v["impr"], v["ctr"] = ctr_of(days, vid, "0000", "9999")
        v["week1"] = first_week(days, vid, published.date()) if days else None
        videos[k] = v
        try:
            rows = curve(h, vid, end)
            if len(rows) >= 20:
                tl = load_json(ROOT / "out" / k / "timeline.json", {})
                a = analyse(k, {"vid": vid, "title": v["title"], "duration": secs(m["contentDetails"]["duration"])},
                            rows, tl)
                v["w30"] = a["marks"][30]
                v["drop"] = a["top_drops"][0] if a["top_drops"] else None
                v["sections"] = a["sections"]
            t = get(h, ANA, ids="channel==MINE", startDate=START, endDate=end, filters=f"video=={vid}",
                    dimensions="insightTrafficSourceType", metrics="views,estimatedMinutesWatched", sort="-views")
            v["sources"] = {r[0]: (int(r[1]), 60 * float(r[2]) / max(1, int(r[1]))) for r in t.get("rows", [])}
        except requests.HTTPError as e:
            v["error"] = str(e)[:120]
    runs, repo, token = [], os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_TOKEN")
    if repo and token:
        r = requests.get(f"https://api.github.com/repos/{repo}/actions/runs", params={"per_page": 100},
                         headers={"Authorization": f"Bearer {token}"}, timeout=60)
        r.raise_for_status()
        runs = r.json()["workflow_runs"]
        # a produce run whose video job was skipped by the "due" check still ends "success": judge the video job
        for run in runs:
            if run["name"] != "produce" or run["conclusion"] != "success":
                continue
            j = requests.get(run["jobs_url"], headers={"Authorization": f"Bearer {token}"}, timeout=60)
            j.raise_for_status()
            run["conclusion"] = next((x["conclusion"] for x in j.json()["jobs"] if x["name"] == "video"), "skipped")
            if run["conclusion"] == "success":
                break
    return videos, uploads, status, runs


def report(data: dict) -> str:
    L = [f"# Checkup {data['generated'][:16]} UTC", "",
         "Written by pipeline/checkup.py (daily, reach.yml). Compared with the median of the other long videos. "
         f"No verdict under {MIN_VIEWS} views or {MIN_AGE_DAYS} days.", ""]
    t = data.get("target") or {}
    if t:
        L += [f"Goal: long video CTR above {t['goal']:.0f}%. Last 7 report days (to {t['last_day']}): "
              f"{t['last7']['ctr']}% on {t['last7']['impressions']} impressions; 7 days before: "
              f"{t['prev7']['ctr']}% on {t['prev7']['impressions']}.", ""]
    L += ["## Findings", ""]
    L += [f"- {f['text']}" for f in data["findings"]] or ["None."]
    L += ["", "## Long videos", "",
          "| Video | Published | Views | 0:30 | Biggest drop | Impr | CTR | Suggested / Home / Search avg s |",
          "|---|---|---|---|---|---|---|---|"]
    for k, v in sorted(data["videos"].items(), key=lambda x: x[1]["published"], reverse=True):
        thin = " (too little data)" if v["views"] < MIN_VIEWS or v["age"] < MIN_AGE_DAYS else ""
        d = v.get("drop")
        src = " / ".join(f"{v['sources'][s][1]:.0f}" if s in v["sources"] else "-"
                         for s in ("RELATED_VIDEO", "SUBSCRIBER", "YT_SEARCH"))
        L.append(f"| {k}{thin} | {v['published']} | {v['views']} | "
                 f"{'-' if v['w30'] is None else f'{100 * v['w30']:.0f}%'} | "
                 f"{f'{fmt(d['t0'])} -{100 * d['drop']:.0f} pt' if d else '-'} | {v['impr']} | "
                 f"{'-' if v['ctr'] is None else f'{v['ctr']:.2f}%'} | {src} |")
    return "\n".join(L) + "\n"


def unseen() -> list[dict]:
    seen = set(load_json(SEEN, []))
    return [f for f in load_json(STORE, {}).get("findings", []) if f["key"] not in seen]


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "new":
        print(f"report: {load_json(STORE, {}).get('generated', 'never')}")
        for f in unseen():
            print(f"- {f['text']}")
        return
    if cmd == "ack":
        save_json(SEEN, sorted(set(load_json(SEEN, [])) | {f["key"] for f in unseen()}))
        return
    now = datetime.now(timezone.utc)
    videos, uploads, status, runs = collect(now)
    days = load_json(ROOT / "radar" / "reach.json", {"days": {}})["days"]
    queue = load_json(ROOT / "shorts" / "queue.json", [])
    topics = load_json(ROOT / "topics.json", {"topics": []})["topics"]
    findings = (judge_pipeline(uploads, status, queue, topics, runs, days, now) + judge_channel(days)
                + judge_videos(videos, days, now, cmd == "all"))
    data = {"generated": now.isoformat(timespec="seconds"), "findings": findings, "videos": videos,
            "target": target(days, {v["id"] for v in videos.values()})}
    save_json(STORE, data)
    REPORT.write_text(report(data))
    print(report(data))


if __name__ == "__main__":
    main()
