"""Find and fetch public-domain machining films on archive.org (free moving footage).

    python tools/motion/archive_films.py search            -> out/films/candidates.json
    python tools/motion/archive_films.py fetch ID [ID ...] -> out/films/<id>.mp4 + contact sheets

Only items whose license is a public-domain mark/CC0, or that are US government films
(Office of Education, Army, Navy, USAF, Bureau of Mines), are accepted. Credits go to
out/films/credits.json.
"""
import json
import subprocess
import sys
from pathlib import Path

import requests

OUT = Path("out/films")
UA = {"User-Agent": "ek-gelir-yt-film-search/1.0"}
QUERIES = [
    'title:("machine shop work")',
    '(title:(lathe) OR subject:(lathe)) AND mediatype:movies',
    '(subject:("machine shop") OR subject:(machining) OR title:(machinist)) AND mediatype:movies',
    'collection:prelinger AND (subject:(steel) OR subject:(machine tools) OR subject:(factories) OR title:(steel))',
    '(title:("cutting tools") OR title:(carbide) OR title:("high speed steel") OR title:(grinding)) AND mediatype:movies',
    '(title:("tool steel") OR title:("metal cutting") OR title:(foundry) OR title:(forging)) AND mediatype:movies',
]
GOV = ("office of education", "u.s. army", "us army", "war department", "u.s. navy", "navy department",
       "bureau of mines", "u.s. office", "army air", "signal corps", "national archives", "niosh")


def pd_ok(md: dict) -> tuple[bool, str]:
    lic = (md.get("licenseurl") or "").lower()
    if "publicdomain" in lic or "/zero/" in lic:
        return True, lic
    # only who made it counts (a description that merely mentions "United States" does not)
    blob = " ".join(str(md.get(k, "")) for k in ("creator", "sponsor", "publisher")).lower()
    if md.get("collection") and "prelinger" in json.dumps(md.get("collection")).lower():
        return True, "Prelinger Archives (public domain)"
    if any(g in blob for g in GOV):
        return True, "US government work (public domain)"
    return False, lic


def search() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    seen, rows = set(), []
    for q in QUERIES:
        r = requests.get("https://archive.org/advancedsearch.php", headers=UA, timeout=60, params={
            "q": q + " AND mediatype:movies", "fl[]": ["identifier", "title", "year", "licenseurl", "creator",
                                                       "sponsor", "collection", "downloads", "description"],
            "rows": 60, "output": "json", "sort[]": "downloads desc"})
        for d in r.json()["response"]["docs"]:
            if d["identifier"] in seen:
                continue
            seen.add(d["identifier"])
            ok, why = pd_ok(d)
            rows.append({"id": d["identifier"], "title": d.get("title"), "year": d.get("year"),
                         "downloads": d.get("downloads"), "pd": ok, "license": why,
                         "desc": str(d.get("description", ""))[:200]})
    rows.sort(key=lambda x: (not x["pd"], -(x["downloads"] or 0)))
    (OUT / "candidates.json").write_text(json.dumps(rows, indent=1))
    for x in rows[:80]:
        print(("PD " if x["pd"] else "-- ") + f'{x["id"]} | {x["year"]} | {x["downloads"]} | {str(x["title"])[:80]}')


def fetch(ids: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    credits = json.loads((OUT / "credits.json").read_text()) if (OUT / "credits.json").exists() else {}
    for ident in ids:
        md = requests.get(f"https://archive.org/metadata/{ident}", headers=UA, timeout=60).json()
        ok, why = pd_ok(md.get("metadata", {}))
        if not ok:
            print(f"skip {ident}: not public domain ({why})")
            continue
        files = [f for f in md["files"] if f["name"].lower().endswith(".mp4")]
        files.sort(key=lambda f: (("512kb" in f["name"].lower()), -int(f.get("size", 0) or 0)))
        if not files:
            print(f"skip {ident}: no mp4")
            continue
        f = files[0]
        if int(f.get("size", 0) or 0) > 1_500_000_000:
            f = files[-1]
        dst = OUT / f"{ident}.mp4"
        print(f"get {ident}/{f['name']} ({int(f.get('size', 0) or 0) / 1e6:.0f} MB)")
        with requests.get(f"https://archive.org/download/{ident}/{f['name']}", headers=UA, stream=True,
                          timeout=120) as r:
            r.raise_for_status()
            with open(dst, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
        m = md["metadata"]
        credits[ident] = {"title": m.get("title"), "year": m.get("year") or m.get("date"), "license": why,
                          "url": f"https://archive.org/details/{ident}"}
        # contact sheet: one frame every 10 s, labelled with the time, for picking clips
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(dst), "-vf",
                        "fps=1/10,scale=320:-2,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
                        "text='%{pts\\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=6x8",
                        str(OUT / f"{ident}-sheet-%02d.jpg")], check=False)
    (OUT / "credits.json").write_text(json.dumps(credits, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "search":
        search()
    else:
        fetch(sys.argv[2:])
