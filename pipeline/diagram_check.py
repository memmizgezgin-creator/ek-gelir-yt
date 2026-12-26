"""Explainer episodes must show the mechanism as step-by-step diagrams (shots-gen.md rule 9).

The rule alone was not followed (115: 1 diagram shot out of 119, 86 AI illustrations), so produce.yml checks the
shot list and sends it back once when diagrams are too few.

    python pipeline/diagram_check.py <id> [--out report.txt]   exit 1: coverage too low, a broken or a dead diagram
    python pipeline/diagram_check.py <id> --valid-only         exit 1: a broken diagram (the build would fail)

Non-explainer scripts always pass. Needs out/<id>/timeline.json (tts.py).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import diagram
from common import OUT, SCRIPTS, find_script, load_json, log, parse_script
from shots import DIAGRAM_MAX_STEP, timing

MIN_SCENES = 3       # diagram shots, one per mechanism section
MIN_SHARE = 0.30     # share of the narration spent on diagrams
MIN_MOVING = 0.5     # share of the diagram shots in which something moves (069: 4 of 12)


def weak(spec: dict) -> list[str]:
    """Diagrams that render but look dead: a step with a caption on empty paper, or too few that move.

    Only asks for the repair pass; unlike a broken diagram it never throws the repaired list away.
    """
    out, moving, count = [], 0, 0
    for i, s in enumerate(spec["shots"], 1):
        if s.get("type") != "diagram":
            continue
        try:
            states = diagram.states(s)
        except Exception:   # reported as broken by check()
            continue
        count += 1
        moving += any(diagram.moving(p) for st in states for p in st["parts"])
        blank = [str(st["step"] + 1) for st in states if not st["parts"] and not st["quote"]]
        if blank:
            out.append(f"shot {i}: step {', '.join(blank)} shows no drawing, only text on empty paper: keep parts on screen")
    if count and moving / count < MIN_MOVING:
        out.append(f"only {moving} of {count} diagrams move: give moving parts to at least half of them")
    return out


def check(spec: dict, sents: list[dict], duration: float) -> tuple[list[str], float, int]:
    """(broken diagram messages, diagram share of the narration, number of diagram shots)."""
    broken, seconds, count = [], 0.0, 0
    try:
        starts, ends = timing(spec, sents, duration)
    except SystemExit:
        return ["shot starts are invalid (see the error above)"], 0.0, 0
    for i, (s, a, b) in enumerate(zip(spec["shots"], starts, ends), 1):
        if s.get("type") != "diagram":
            continue
        try:
            diagram.frames(s)
            st = diagram.step_starts(s, sents, a, b)
            # the pace gate (verify.py) fails the build on a longer step, so it counts as broken here too
            for k, (x, y) in enumerate(zip(st, st[1:] + [b]), 1):
                if y - x > DIAGRAM_MAX_STEP + 0.05:
                    raise ValueError(f"step {k} stays {y - x:.1f}s on screen (maximum {DIAGRAM_MAX_STEP:.0f}s): add a step")
        except Exception as e:   # any bad spec (missing key, wrong type) would also stop the render
            broken.append(f"shot {i}: {type(e).__name__}: {e}")
            continue
        count += 1
        seconds += b - a
    return broken, seconds / duration if duration else 0.0, count


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--out", default="")
    ap.add_argument("--valid-only", action="store_true")
    a = ap.parse_args()
    if parse_script(find_script(a.vid)).meta.get("skeleton") != "explainer":
        log(f"diagram check {a.vid}: not an explainer, skipped")
        return
    tl = load_json(OUT / a.vid / "timeline.json")
    spec = load_json(SCRIPTS / f"{a.vid}.shots.json")
    if not tl or not spec:
        sys.exit(f"diagram check {a.vid}: timeline.json or shot list missing")
    broken, share, count = check(spec, tl["sentences"], tl["duration"])
    low = not a.valid_only and (count < MIN_SCENES or share < MIN_SHARE)
    dull = [] if a.valid_only else weak(spec)
    lines = [f"diagram check {a.vid}: {count} diagram scenes, {share:.0%} of the narration "
             f"(minimum {MIN_SCENES} scenes and {MIN_SHARE:.0%})"] + broken + dull
    print("\n".join(lines))
    if a.out:
        Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    if broken or low or dull:
        sys.exit(1)


if __name__ == "__main__":
    main()
