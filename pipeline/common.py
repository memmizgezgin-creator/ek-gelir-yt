"""Shared helpers: paths, script parsing, logging."""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
ASSETS = ROOT / "assets"
OUT = ROOT / "out"
MODELS = ROOT / "models"
TOPICS = ROOT / "topics.json"


def log(msg: str) -> None:
    print(f"[ek-gelir-yt] {msg}", flush=True)


def fail(msg: str) -> None:
    print(f"[ek-gelir-yt] ERROR: {msg}", file=sys.stderr, flush=True)
    sys.exit(1)


@dataclass
class Section:
    index: int
    title: str
    image_keys: list[str]
    paragraphs: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n\n".join(self.paragraphs)


@dataclass
class Script:
    meta: dict
    sections: list[Section]

    @property
    def vid(self) -> str:
        return str(self.meta["id"])

    @property
    def word_count(self) -> int:
        return sum(len(s.text.split()) for s in self.sections)


def find_script(vid: str) -> Path:
    hits = sorted(SCRIPTS.glob(f"{vid}-*.md"))
    hits = [h for h in hits if not h.name.endswith("-check.md")]
    if not hits:
        # video rendered earlier whose script was lost: front matter only record
        meta = OUT / vid / "meta.md"
        if meta.exists():
            return meta
        fail(f"no script for id {vid} in {SCRIPTS}")
    return hits[0]


def parse_script(path: Path) -> Script:
    raw = path.read_text(encoding="utf-8")
    meta: dict = {}
    m = re.match(r"^---\n(.*?)\n---\n", raw, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        raw = raw[m.end():]
    sections: list[Section] = []
    cur: Section | None = None
    buf: list[str] = []

    def flush_par():
        if cur is not None and buf:
            par = " ".join(x.strip() for x in buf).strip()
            if par:
                cur.paragraphs.append(par)
        buf.clear()

    for line in raw.splitlines():
        if line.startswith("## "):
            flush_par()
            cur = Section(len(sections) + 1, line[3:].strip(), [])
            sections.append(cur)
        elif cur is not None and line.lower().startswith("images:"):
            cur.image_keys = [k.strip() for k in line.split(":", 1)[1].split(",") if k.strip()]
        elif line.lower().startswith("on screen:"):
            continue
        elif not line.strip():
            flush_par()
        elif cur is not None:
            buf.append(line)
    flush_par()
    if "id" not in meta:
        fail(f"{path.name}: front matter needs an id")
    return Script(meta, sections)


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])", text.strip())
    return [p.strip() for p in parts if p.strip()]


def load_json(p: Path, default=None):
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def save_json(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ---- spoken numbers: Kokoro reads "1818" as "one thousand eight hundred eighteen", nobody says a year like that
_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
_UNITS_AFTER = re.compile(r"\s*(?:°|%|degrees?|percent|rpm|revolutions|metres?|meters?|mm|millimet|centimet|cm|km|kilomet|feet|foot|ft|inch|inches|miles?|tons?|tonnes?|pounds?|lbs?|kg|kilo|grams?|dollars?|marks?|francs?|pieces?|workers?|men|people|employees|units?|tools?|copies|times|hours?|minutes?|seconds?|surface|sfm|m/min|horsepower|hp|watts?)\b", re.I)


def _two(n: int) -> str:
    if n < 20:
        return _ONES[n]
    return _TENS[n // 10] + ("" if n % 10 == 0 else "-" + _ONES[n % 10])


def say_year(y: int, plural: bool = False) -> str:
    """1818 -> eighteen eighteen, 1907 -> nineteen oh seven, 1900 -> nineteen hundred, 2005 -> two thousand five,
    2019 -> twenty nineteen; plural: 1920s -> nineteen twenties, 1800s -> eighteen hundreds."""
    hi, lo = divmod(y, 100)
    if 2000 <= y <= 2009:
        words = "two thousand" + ("" if lo == 0 else " " + _ONES[lo])
        return words + ("s" if plural else "")
    if lo == 0:
        return _two(hi) + (" hundreds" if plural else " hundred")
    tail = ("oh " + _ONES[lo]) if lo < 10 else _two(lo)
    if plural:
        tail = tail[:-1] + "ies" if tail.endswith("y") else tail + "s"
    return f"{_two(hi)} {tail}"


def speakable(text: str) -> str:
    """Text for the voice only (captions keep the digits). Years 1100-2099 are said the way people say them."""
    def rep(m: re.Match) -> str:
        num, s = m.group(1), m.group(2)
        y = int(num)
        if not 1100 <= y <= 2099:
            return m.group(0)
        if not s and _UNITS_AFTER.match(text, m.end()):
            return m.group(0)          # "1500 degrees", "3000 rpm" are quantities, not years
        start = m.start()
        if start and text[start - 1] in "$€£":
            return m.group(0)
        return say_year(y, plural=bool(s))
    return re.sub(r"(?<![\d,.])(\d{4})('?s)?(?![\d,.]\d)(?!,\d)", rep, text)
