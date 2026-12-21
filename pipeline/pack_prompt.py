"""Prints prompts/packaging-review.md for one episode. With a problems file (from title_check.py and
pace_check.py) the prompt asks the second packaging round to fix exactly those; with --scan <file> the first
round gets the boredom scan (pace_check.py) of the untouched script.
Usage: python pipeline/pack_prompt.py <id> [problems] [--scan pace-file]"""
import datetime
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
scan = None
if "--scan" in args:
    k = args.index("--scan")
    scan = args[k + 1] if k + 1 < len(args) else None
    args = args[:k] + args[k + 2:]
vid = args[0]
extra = ""
if len(args) > 1 and Path(args[1]).exists():
    extra = ("\nThe automatic checks (pipeline/title_check.py and pipeline/pace_check.py) found these problems "
             "after the first pass. Fix every one of them:\n" + Path(args[1]).read_text(encoding="utf-8"))
if scan and Path(scan).exists():
    found = Path(scan).read_text(encoding="utf-8").strip()
    if found and found != "ok":
        extra += ("\nThe boredom scan (pipeline/pace_check.py, time codes at 150 words per minute) marked these "
                  "spots in the script as it is now. Job 4 below fixes them:\n" + found + "\n")
text = (ROOT / "prompts" / "packaging-review.md").read_text(encoding="utf-8")
print(text.replace("{{ID}}", vid).replace("{{DATE}}", datetime.date.today().isoformat())
      .replace("{{PROBLEMS}}", extra))
