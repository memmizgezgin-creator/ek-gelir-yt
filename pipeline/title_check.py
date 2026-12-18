"""Checks the title rules and the first 30 seconds of a script (Murat 2026-12-17).

Title: one physical impossibility or circular paradox and a question ("You Can't X. So How ...?", "To Make X, You
Need X. So How?", "Why Does <action> <opposite result>?"), the object as subject; no person, no year, no history
words; never a label for the object ("The <thing> That <does>"), 2026-12-18.
Hook: the title's question is heard in the first sentences; no year in the first 30 seconds.

Usage: python pipeline/title_check.py <id> [--out file]
Exit 1 with the problems listed when a rule is broken, so produce.yml can send the script back for one more
packaging pass. Names cannot be found reliably by a script; the packaging prompt checks those.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import find_script, parse_script  # noqa: E402

BANNED = ["history", "story", "stories", "tale", "saga", "legend", "untold", "forgotten", "lost", "inventor",
          "inventors", "genius", "secret", "secrets", "what happened to", "biography"]
PERSON = ["he", "she", "they", "his", "her", "him", "their", "man", "men", "woman", "women", "engineer",
          "engineers", "grinder", "grinders", "worker", "workers", "who"]
STOP = {"the", "a", "an", "of", "to", "in", "on", "and", "or", "that", "this", "it", "its", "with", "without",
        "how", "why", "did", "does", "do", "was", "were", "is", "are", "you", "your", "could", "can", "for",
        "from", "into", "at", "by", "so", "but", "not", "no", "when", "what", "be", "been", "has", "had"}
HOOK_WORDS = 70        # about 30 s at 145 words per minute
QUESTION_WORDS = 40    # the title's question is heard by about second 15


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def stem(w: str) -> str:
    for end in ("ing", "ed", "es", "s"):
        if w.endswith(end) and len(w) - len(end) >= 3:
            w = w[: -len(end)]
            return w[:-1] if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "ls" else w
    return w


def content(text: str) -> set[str]:
    return {stem(w) for w in words(text) if w not in STOP and len(w) > 2}


FORMS = {
    "a/b": re.compile(r"\bso how\b", re.I),
    "c": re.compile(r"^(why|how)\s+(does|do|did|can|could|is|are|was|were)\b", re.I),
}
LABEL = re.compile(r"^(the|a|an)\s+.+\s+that\s+", re.I)


def form(title: str) -> str:
    for k, rx in FORMS.items():
        if rx.search(title):
            return k
    return ""


def check_title(title: str, label: str) -> list[str]:
    problems = []
    if LABEL.match(title.strip()):
        problems.append(f'{label}: label title "The <thing> That ..." names the object instead of posing an '
                        f'impossibility; write "You Can\'t X. So How ...?" or "Why Does X ...?" ("{title}")')
    elif not form(title):
        problems.append(f'{label}: no impossibility question; use "<impossible fact>. So How ...?" or '
                        f'"Why Does <action> <opposite result>?" ("{title}")')
    if title and not title.strip().endswith("?"):
        problems.append(f"{label}: must end with a question mark")
    low = " " + " ".join(words(title)) + " "
    for b in BANNED:
        if f" {b} " in low:
            problems.append(f'{label}: history or biography word "{b}" ("{title}")')
    for p in PERSON:
        if f" {p} " in low:
            problems.append(f'{label}: a person is the subject or appears ("{p}"); make the object the subject')
    if re.search(r"\b(1[0-9]{3}|20[0-9]{2})\b", title):
        problems.append(f'{label}: contains a year ("{title}")')
    if "\u2014" in title or "\u2013" in title:
        problems.append(f"{label}: em or en dash")
    if len(title) > 70:
        problems.append(f"{label}: {len(title)} characters, keep it under 70")
    return problems


def first_words(body: str, n: int) -> str:
    lines = [l for l in body.splitlines() if l.strip() and not l.startswith("#") and not l.startswith("images:")]
    return " ".join(" ".join(lines).split()[:n])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--out")
    args = ap.parse_args()
    path = find_script(args.vid)
    script = parse_script(path)
    meta = script.meta
    raw = path.read_text(encoding="utf-8")
    body = raw.split("\n---", 2)[-1] if raw.startswith("---") else raw

    problems = check_title(meta.get("title", ""), "title")
    for k in ("title_2", "title_3"):
        if meta.get(k):
            problems += check_title(meta[k], k)
        else:
            problems.append(f"{k}: missing (Test & Compare needs 3 titles)")

    forms = [form(meta.get(k, "")) for k in ("title", "title_2", "title_3") if meta.get(k)]
    if len(forms) == 3 and len(set(forms)) < 2:
        problems.append("titles: all three use the same form; mix 'So how' and 'Why does' for Test & Compare")

    hook = first_words(body, HOOK_WORDS)
    if re.search(r"\b(1[0-9]{3}|20[0-9]{2})\b", hook):
        problems.append(f"hook: a year in the first {HOOK_WORDS} words (about 30 s); move it after the hook")
    want = content(meta.get("title", ""))
    heard = content(first_words(body, QUESTION_WORDS))
    if want and len(want & heard) < max(1, round(len(want) * 0.5)):
        problems.append(f"hook: the first {QUESTION_WORDS} words do not ask the title's question "
                        f"(title words heard: {sorted(want & heard)} of {sorted(want)})")

    report = "\n".join(f"- {p}" for p in problems) or "ok"
    print(f"title check {args.vid}:\n{report}")
    if args.out:
        Path(args.out).write_text(report + "\n", encoding="utf-8")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
