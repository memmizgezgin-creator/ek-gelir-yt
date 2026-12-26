"""Moving footage fallback chain (zero cost, never fatal).

Order: archive.org public-domain films (Prelinger, US government), Wikimedia Commons video,
Pixabay video (only if PIXABAY_API_KEY is set). Whatever is found lands in assets/<id>/films/
and gets a license record in out/<id>/credits.json. Nothing found = no films, the renderer
keeps using Ken Burns stills. shots.py turns overused photo shots into film shots.

Usage: python pipeline/films.py <id>
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path

import requests

from common import ASSETS, OUT, find_script, load_json, log, parse_script, save_json
from images import license_ok, strip_html, UA

MAX_FILMS = 6
MAX_BYTES = 220_000_000
MIN_SECONDS = 60
NEWEST_YEAR = 1977   # later uploads are modern material whose "public domain" tag is only the uploader's claim
GOV = ("office of education", "u.s. army", "us army", "war department", "u.s. navy", "navy department",
       "bureau of mines", "u.s. office", "army air", "signal corps", "national archives", "niosh")
ARCHIVE_QUERIES = [
    '(title:("machine shop") OR title:(lathe) OR subject:("machine shop") OR subject:(machining)) AND mediatype:movies',
    'collection:prelinger AND (subject:(steel) OR subject:("machine tools") OR subject:(factories) OR title:(steel))',
    '(title:("cutting tools") OR title:(grinding) OR title:("metal cutting") OR title:(forging) OR title:(foundry)) AND mediatype:movies',
    'collection:prelinger AND (title:(industry) OR title:(factory) OR title:(workers)) AND mediatype:movies',
]
COMMONS_QUERIES = ["machine shop", "lathe machining", "steel factory", "forging", "grinding machine", "milling machine"]
PIXABAY_QUERIES = ["machining", "lathe", "metal cutting", "steel factory", "cnc", "workshop"]


def duration(p: Path) -> float:
    try:
        return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                              "-of", "csv=p=0", str(p)], text=True).strip())
    except Exception:
        return 0.0


def download(url: str, dst: Path) -> bool:
    try:
        with requests.get(url, headers={"User-Agent": UA}, stream=True, timeout=120) as r:
            r.raise_for_status()
            size = 0
            with open(dst, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise ValueError("file too large")
                    fh.write(chunk)
        return True
    except Exception as exc:
        log(f"film download failed {url[:80]}: {exc}")
        dst.unlink(missing_ok=True)
        return False


def pd_ok(md: dict) -> tuple[bool, str]:
    lic = (md.get("licenseurl") or "").lower()
    if "publicdomain" in lic or "/zero/" in lic:
        return True, "Public domain"
    blob = " ".join(str(md.get(k, "")) for k in ("creator", "sponsor", "publisher")).lower()
    if "prelinger" in json.dumps(md.get("collection", "")).lower():
        return True, "Public domain (Prelinger Archives)"
    if any(g in blob for g in GOV):
        return True, "Public domain (US government work)"
    return False, ""


def topic_queries(vid: str) -> list[str]:
    """archive.org searches from the script's "film_queries: a | b | c" front matter line.

    All words of a term must match, in any order: an exact phrase of three or four words matches nothing
    (093 "Lancaster bomber 1943": 0 results). Years are dropped. The first two words of each longer term
    are tried after all the full terms, for when those find too little.
    """
    try:
        words = parse_script(find_script(vid)).meta.get("film_queries", "")
    except SystemExit:
        return []
    terms = []
    for t in words.split("|"):
        w = [x for x in re.sub(r"[^\w \-]", "", t).split() if len(x) > 2 and not x.isdigit()]
        if w:
            terms.append(w)
    terms = terms[:6]
    groups = [w for w in terms] + [w[:2] for w in terms if len(w) > 2]
    queries = [" AND ".join(f'"{x}"' for x in w) for w in groups]
    return [f"(title:({q}) OR subject:({q})) AND mediatype:movies" for q in dict.fromkeys(queries)]


def period_ok(year, dated_only: bool) -> bool:
    """069 got a 2024 TV series and an undated weather clip (matched on the surname Wolfram)."""
    y = str(year or "")[:4]
    return int(y) <= NEWEST_YEAR if y.isdigit() else not dated_only


def from_archive(dest: Path, credits: list[dict], want: int, queries: list[str] | None = None,
                 per_query: int = MAX_FILMS, seen: set | None = None, dated_only: bool = False) -> int:
    got, seen = 0, set() if seen is None else seen
    for q in queries if queries is not None else ARCHIVE_QUERIES:
        if got >= want:
            break
        try:
            r = requests.get("https://archive.org/advancedsearch.php", headers={"User-Agent": UA}, timeout=60, params={
                "q": q, "fl[]": ["identifier", "title", "year", "licenseurl", "creator", "sponsor", "collection"],
                "rows": 40, "output": "json", "sort[]": "downloads desc"})
            docs = r.json()["response"]["docs"]
        except Exception as exc:
            log(f"archive.org search failed: {exc}")
            continue
        log(f"archive.org {len(docs)} results: {q}")
        before = got
        for d in docs:
            if got >= want or got - before >= per_query:
                break
            ident = d["identifier"]
            ok, lic = pd_ok(d)
            if ident in seen or not ok or not period_ok(d.get("year"), dated_only):
                continue
            seen.add(ident)
            try:
                md = requests.get(f"https://archive.org/metadata/{ident}", headers={"User-Agent": UA}, timeout=60).json()
            except Exception:
                continue
            files = [f for f in md.get("files", []) if f.get("name", "").lower().endswith(".mp4")
                     and 8_000_000 < int(f.get("size", 0) or 0) < MAX_BYTES]
            if not files:
                continue
            f = sorted(files, key=lambda x: -int(x.get("size", 0) or 0))[0]
            name = f"ia-{ident}.mp4"
            path = dest / name
            if not download(f"https://archive.org/download/{ident}/{f['name']}", path):
                continue
            if duration(path) < MIN_SECONDS:
                path.unlink(missing_ok=True)
                continue
            m = md.get("metadata", {})
            credits.append({"key": "film", "file": name, "title": f"{d.get('title', ident)} ({d.get('year') or m.get('date', 'n.d.')})",
                            "license": lic, "license_url": "", "artist": str(d.get("creator") or d.get("sponsor") or "Unknown")[:120],
                            "credit": "Internet Archive", "source": f"https://archive.org/details/{ident}"})
            got += 1
            log(f"film from archive.org: {ident}")
    return got


def from_commons(dest: Path, credits: list[dict], want: int) -> int:
    got = 0
    s = requests.Session()
    s.headers["User-Agent"] = UA
    for q in COMMONS_QUERIES:
        if got >= want:
            break
        try:
            r = s.get("https://commons.wikimedia.org/w/api.php", timeout=30, params={
                "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 12,
                "gsrsearch": f"{q} filetype:video", "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime|mediatype"})
            pages = sorted(r.json().get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        except Exception as exc:
            log(f"commons video search failed: {exc}")
            continue
        time.sleep(1.5)
        for p in pages:
            if got >= want:
                break
            info = (p.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata", {})
            lic = license_ok(meta)
            if not lic or not info.get("url") or info.get("size", 0) > MAX_BYTES:
                continue
            ext = info["url"].rsplit(".", 1)[-1].lower()
            if ext not in ("webm", "ogv", "mp4"):
                continue
            name = f"wc-{got + 1}-{abs(hash(p['title'])) % 10**6}.{ext}"
            path = dest / name
            if not download(info["url"], path):
                continue
            if duration(path) < 15:
                path.unlink(missing_ok=True)
                continue
            credits.append({"key": "film", "file": name, "title": p["title"], "license": lic,
                            "license_url": strip_html(meta.get("LicenseUrl", {}).get("value", "")),
                            "artist": (strip_html(meta.get("Artist", {}).get("value", "")).splitlines() or ["Unknown author"])[0][:120] or "Unknown author",
                            "credit": strip_html(meta.get("Credit", {}).get("value", "")),
                            "source": info.get("descriptionurl", "")})
            got += 1
            log(f"film from Commons: {p['title']}")
    return got


def from_pixabay(dest: Path, credits: list[dict], want: int) -> int:
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key:
        log("no PIXABAY_API_KEY, Pixabay video skipped")
        return 0
    got = 0
    for q in PIXABAY_QUERIES:
        if got >= want:
            break
        try:
            r = requests.get("https://pixabay.com/api/videos/", timeout=30,
                             params={"key": key, "q": q, "per_page": 8, "safesearch": "true"})
            hits = r.json().get("hits", [])
        except Exception as exc:
            log(f"pixabay search failed: {exc}")
            continue
        for h in hits:
            if got >= want:
                break
            v = (h.get("videos", {}).get("medium") or h.get("videos", {}).get("small") or {})
            if not v.get("url") or h.get("duration", 0) < 8:
                continue
            name = f"px-{h['id']}.mp4"
            path = dest / name
            if not download(v["url"], path):
                continue
            credits.append({"key": "film", "file": name, "title": f"Pixabay video {h['id']}", "license": "Pixabay Content License",
                            "license_url": "https://pixabay.com/service/license-summary/", "artist": h.get("user", "Pixabay"),
                            "credit": "Pixabay", "source": h.get("pageURL", "https://pixabay.com")})
            got += 1
            log(f"film from Pixabay: {h['id']}")
    return got


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    vid = ap.parse_args().vid
    dest = ASSETS / vid / "films"
    dest.mkdir(parents=True, exist_ok=True)
    credits_file = OUT / vid / "credits.json"
    credits = [c for c in load_json(credits_file, []) if c.get("key") != "film"]
    film_credits: list[dict] = []
    have = len(list(dest.glob("*")))
    if have:
        log(f"films already present: {have}")
    try:
        # films about the episode's subject first (at most 2 per search), then general workshop footage
        seen: set = set()
        n = from_archive(dest, film_credits, MAX_FILMS, topic_queries(vid), 2, seen, dated_only=True)
        if n < MAX_FILMS:
            n += from_archive(dest, film_credits, MAX_FILMS - n, seen=seen)
        if n < MAX_FILMS:
            n += from_commons(dest, film_credits, MAX_FILMS - n)
        if n < MAX_FILMS:
            n += from_pixabay(dest, film_credits, MAX_FILMS - n)
    except Exception as exc:     # never fatal: stills keep working
        log(f"film chain stopped: {exc}")
    save_json(credits_file, credits + film_credits)
    txt = OUT / vid / "credits.txt"
    if film_credits and txt.exists():
        with open(txt, "a", encoding="utf-8") as fh:
            for c in film_credits:
                fh.write(f"film {c['file']}: {c['title']} | {c['artist']} | {c['license']} | {c['source']}\n")
    log(f"{len(film_credits)} films with license records")


if __name__ == "__main__":
    main()
