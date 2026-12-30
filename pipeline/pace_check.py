"""Boredom scan of a long-video script, before any audio exists (Murat 2026-12-17, "dopamine" retention pack).

Marks, with time codes estimated at 200 words per minute of speech (plus a pause per sentence) (or real times from out/<id>/timeline.json when it exists):
  - first sentence: must land in about 3 seconds (<= 14 words) and start on the thing itself, not on a setup
    ("Imagine", "In 1900", "For centuries", "Every machine shop", "Have you ever", "Welcome", "Today").
  - long intro: the first section (the hook) runs over 45 s, or the title's question is not asked by about 15 s.
  - re-hook gaps: a stretch longer than REHOOK_MAX seconds with no new open loop. An open loop is a question to
    the viewer (a sentence ending in "?") or an explicit tease ("but there was a catch", "that is not the strange
    part", "we will come back to", "the answer", "nobody expected", "it went wrong" ...).
  - tempo drops: a sentence over 32 words (hard to follow by ear), or 3 or more sentences in a row over 24 words.
  - opening drift (our own retention data, docs/retention.md 2026-12-17): every long video loses its biggest single
    chunk between 0:20 and 0:35, right on a framing sentence ("That moment started a long argument", "At stake was
    who owned a heat treatment", "This is the story of", "the steel he made shaped metal cutting for generations").
    Between 0:12 and 0:50 every sentence must be a concrete event, object or number; framing words are marked.
  - twist: at least one reversal line in the middle of the episode (between 25 % and 75 % of its length).

Usage: python pipeline/pace_check.py <id> [--out file] [--append]
Exit 1 when something is marked, so produce.yml can hand the list to the packaging pass. The thresholds come
from the competitor study and the dopamine pack; docs/retention.md (pipeline/retention.py) checks them against
our own retention curves.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import OUT, find_script, parse_script  # noqa: E402

WPM = 200                     # speech only, am_michael at tts.TEMPO (measured 2026-12-29: 202 to 208)
FIRST_MAX_WORDS = 14          # about 3 to 5 s spoken
HOOK_SECTION_MAX = 45.0       # first section, seconds
QUESTION_BY = 15.0            # the title's question is asked by about this second
REHOOK_MAX = 90.0             # longest stretch without a new open loop (60 to 90 s rule)
LONG_SENTENCE = 32
HEAVY_SENTENCE = 24
SLOW_OPENERS = ("imagine", "in the year", "for centuries", "for hundreds", "for thousands", "throughout history",
                "every machine shop", "since the dawn", "have you ever", "welcome", "today we", "in this video",
                "once upon", "long ago", "back in", "it was the year")
TEASE = [r"\bbut (there was|there is|it was|that was) (a|one) (catch|problem|snag)", r"\bthe catch\b",
         r"\bnot the (strange|strangest|real|whole|worst|best) part\b", r"\bcome back to\b", r"\bin a moment\b",
         r"\blater (in this|we|you)\b", r"\byou will see\b", r"\byou'll see\b", r"\bthe answer\b",
         r"\bnobody (expected|knew|noticed|could)\b", r"\bno one (expected|knew|noticed|could)\b",
         r"\bwent wrong\b", r"\bthe problem was\b", r"\bhere is the (strange|odd|twist|catch)", r"\bhere's the\b",
         r"\bthat is where\b", r"\bthen something\b", r"\bwhat (happened|came) next\b", r"\bthe real reason\b",
         r"\bbut why\b", r"\bthe question (is|was)\b", r"\bkeep that (number|in mind)\b", r"\bremember that\b",
         r"\bhold on\b", r"\bwait\b", r"\bit failed\b", r"\bbackfired\b"]
DRIFT_FROM, DRIFT_TO = 12.0, 50.0
DRIFT = (r"\b(argument|debate|story|stories|at stake|generations|century|centuries|decades|legacy|shaped|"
         r"changed the world|forever|this film|this video|in this|part (one|two|three|four|five|six) of|"
         r"this is the|answers? (it|that|this)|to answer that|we will follow|sounds impossible)\b")
TWIST = [r"\bturned out\b", r"\bthe opposite\b", r"\bwas wrong\b", r"\bwere wrong\b", r"\bbackfired\b",
         r"\bnot what\b", r"\binstead\b", r"\bironically\b", r"\bthe twist\b", r"\bnobody expected\b",
         r"\bthe reverse\b", r"\bexactly backwards\b", r"\bupside down\b", r"\bit was not\b", r"\bit wasn't\b"]


def sentences_from_script(vid: str) -> tuple[list[dict], dict]:
    script = parse_script(find_script(vid))
    out, t = [], 0.0
    for sec in script.sections:
        for par in sec.paragraphs:
            for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])", par):
                s = s.strip()
                if not s:
                    continue
                n = len(s.split())
                d = n * 60 / WPM
                out.append({"section": sec.index, "start": t, "end": t + d, "text": s, "words": n})
                t += d + 0.35
    return out, script.meta


def sentences_from_timeline(vid: str) -> list[dict] | None:
    p = OUT / vid / "timeline.json"
    if not p.exists():
        return None
    tl = json.loads(p.read_text(encoding="utf-8"))
    sents = tl.get("sentences") or []
    for s in sents:
        s["words"] = len(s["text"].split())
    return sents or None


def fmt(t: float) -> str:
    return f"{int(t // 60)}:{int(t % 60):02d}"


def is_loop(text: str) -> bool:
    low = text.lower()
    return text.rstrip().endswith("?") or any(re.search(p, low) for p in TEASE)


def is_roadmap(text: str) -> bool:
    """A list of the parts to come ("Trapped carbon, a blue blade, alloy steel...") or "the answer was X, Y and Z"."""
    low = text.lower()
    if re.search(r"\bthe answer (is|was)\b.*(,| and )", low):
        return True
    parts = [p.split() for p in low.rstrip(".!").split(",")]
    verbs = r"\b(is|are|was|were|has|have|had|can|will|would|does|do|did|[a-z]+s (the|a|it)|it|you|they)\b"
    return len(parts) >= 3 and all(0 < len(p) <= 10 for p in parts) and not re.search(verbs, low)


def scan(sents: list[dict], title: str) -> tuple[list[str], dict]:
    problems: list[str] = []
    if not sents:
        return ["no sentences found"], {}
    end = sents[-1]["end"]
    first = sents[0]
    if first["words"] > FIRST_MAX_WORDS:
        problems.append(f"0:00 first sentence is {first['words']} words (about {first['words'] * 60 / WPM:.0f} s); "
                        f"the first 3 seconds must already show the object or the result: \"{first['text'][:120]}\"")
    if first["text"].lower().startswith(SLOW_OPENERS):
        problems.append(f"0:00 first sentence opens on a setup, not on the thing itself: \"{first['text'][:100]}\"")
    sec1 = [s for s in sents if s["section"] == first["section"]]
    if sec1 and sec1[-1]["end"] > HOOK_SECTION_MAX + 15:
        problems.append(f"0:00-{fmt(sec1[-1]['end'])} long intro: the first section runs {sec1[-1]['end']:.0f} s; "
                        f"keep the hook under {HOOK_SECTION_MAX:.0f} s and start answering in section 2")
    q = next((s for s in sents if s["text"].rstrip().endswith("?")), None)
    if q is None or q["start"] > QUESTION_BY:
        problems.append(f"0:00-{fmt(QUESTION_BY)} no question to the viewer by second {QUESTION_BY:.0f}"
                        + (f" (first one at {fmt(q['start'])})" if q else ""))
    for s in sents:
        if DRIFT_FROM <= s["start"] <= DRIFT_TO and s["words"] > 3 and not s["text"].rstrip().endswith("?") and (
                re.search(DRIFT, s["text"].lower()) or s["text"].startswith("And ")):
            problems.append(f"{fmt(s['start'])} opening drift: a framing line in the window where every video loses "
                            f"most (0:20-0:35); replace it with a concrete event, object or number: \"{s['text'][:100]}\"")
    for s in sents:
        if DRIFT_FROM <= s["start"] <= DRIFT_TO and is_roadmap(s["text"]):
            problems.append(f"{fmt(s['start'])} roadmap line in the opening: listing the answer loses viewers (115, "
                            f"093); delete it and show the first piece of the answer instead: \"{s['text'][:100]}\"")
    # re-hook gaps
    loops = [s["start"] for s in sents if is_loop(s["text"])]
    marks = [0.0] + loops + [end]
    gaps = []
    for a, b in zip(marks, marks[1:]):
        if b - a > REHOOK_MAX:
            gaps.append((a, b))
            near = next((s for s in sents if s["start"] >= a + REHOOK_MAX * 0.6), None)
            problems.append(f"{fmt(a)}-{fmt(b)} tempo drop: {b - a:.0f} s without a new open loop (question or tease); "
                            f"add one near {fmt(a + 60)}"
                            + (f", around: \"{near['text'][:90]}\"" if near else ""))
    # long sentences
    run = 0
    for i, s in enumerate(sents):
        if s["words"] > LONG_SENTENCE:
            problems.append(f"{fmt(s['start'])} sentence of {s['words']} words, split it: \"{s['text'][:90]}\"")
        run = run + 1 if s["words"] > HEAVY_SENTENCE else 0
        if run == 3:
            problems.append(f"{fmt(sents[i - 2]['start'])} three long sentences in a row (over {HEAVY_SENTENCE} words); "
                            f"break the rhythm with a short line")
    # twist in the middle
    mid = [s for s in sents if 0.25 * end <= s["start"] <= 0.75 * end]
    if not any(any(re.search(p, s["text"].lower()) for p in TWIST) for s in mid):
        problems.append(f"{fmt(0.25 * end)}-{fmt(0.75 * end)} no reversal in the middle: add one line where the "
                        f"obvious answer turns out wrong (a twist)")
    stats = {"duration": round(end), "open_loops": len(loops), "longest_gap": round(max(b - a for a, b in
             zip(marks, marks[1:]))), "gaps_over_max": len(gaps),
             "first_sentence_words": first["words"], "first_question_at": round(q["start"]) if q else None}
    return problems, stats


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--out")
    ap.add_argument("--append", action="store_true", help="append to --out instead of overwriting")
    ap.add_argument("--timeline", action="store_true", help="use real times from out/<id>/timeline.json")
    args = ap.parse_args()
    sents, meta = sentences_from_script(args.vid)
    if args.timeline:
        sents = sentences_from_timeline(args.vid) or sents
    problems, stats = scan(sents, meta.get("title", ""))
    report = "\n".join(f"- pace: {p}" for p in problems)
    print(f"pace check {args.vid} {json.dumps(stats)}:\n{report or 'ok'}")
    if args.out:
        mode = "a" if args.append else "w"
        with open(args.out, mode, encoding="utf-8") as f:
            if args.append and report:
                f.write(report + "\n")
            elif not args.append:
                f.write((report or "ok") + "\n")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
