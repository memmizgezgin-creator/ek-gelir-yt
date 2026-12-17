"""Prints prompts/packaging-review.md for one episode. With a problems file (from title_check.py) the prompt
asks the second packaging round to fix exactly those. Usage: python pipeline/pack_prompt.py <id> [problems]"""
import datetime
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
vid = sys.argv[1]
extra = ""
if len(sys.argv) > 2 and Path(sys.argv[2]).exists():
    extra = ("\nThe automatic check (pipeline/title_check.py) found these problems after the first pass. "
             "Fix every one of them:\n" + Path(sys.argv[2]).read_text(encoding="utf-8"))
text = (ROOT / "prompts" / "packaging-review.md").read_text(encoding="utf-8")
print(text.replace("{{ID}}", vid).replace("{{DATE}}", datetime.date.today().isoformat())
      .replace("{{PROBLEMS}}", extra))
