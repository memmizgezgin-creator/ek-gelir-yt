"""Tool-less LLM runner for the text steps of the pipeline (script, shots, shorts, visual QA).

Default provider: Google Gemini free tier (secret GEMINI_API_KEY). produce.yml uses Claude
(claude-code-action, Max subscription) only when this runner is not configured or fails.

    python pipeline/llm_task.py <script|shots|shorts|qa> <id> [slug] [title]

The model cannot read files or run tools here, so every file it needs is pasted into the prompt and it
answers with file blocks:

    === FILE: scripts/004-x.md ===
    ...content...
    === END ===

Only whitelisted output paths are written. Fact-checking uses Gemini's Google Search grounding.
"""
from __future__ import annotations

import base64
import glob
import json
import os
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, fail, log  # noqa: E402

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
# Free-tier friendly order. A model that is rate limited or removed falls through to the next one.
MODELS = {
    "script": [os.environ.get("GEMINI_MODEL_SCRIPT", "gemini-2.5-pro"), "gemini-2.5-flash"],
    "default": [os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"), "gemini-2.5-flash-lite"],
}
BLOCK = re.compile(r"=== FILE: (.+?) ===\n(.*?)\n=== END ===", re.S)

WRAPPER = """You are running inside an automated pipeline with NO tools: you cannot read files, browse or run commands.
Every file you need is pasted below. Where the task says to read a file, use the pasted copy.
{search_note}
Answer ONLY with the files you must write, each in exactly this form (no code fences around the block, no other text):

=== FILE: <path> ===
<complete file content>
=== END ===

Allowed output paths: {allowed}

TASK
----
{task}

PASTED FILES
------------
{files}
"""


def read(p: str, limit: int | None = None) -> str:
    f = ROOT / p
    if not f.exists():
        return f"(missing: {p})"
    t = f.read_text(encoding="utf-8", errors="replace")
    return t[:limit] if limit else t


def paste(paths: list[str], limit: int | None = None) -> str:
    return "\n\n".join(f"##### {p}\n{read(p, limit)}" for p in paths)


def one(pattern: str) -> str | None:
    hits = sorted(g for g in glob.glob(str(ROOT / pattern)) if not g.endswith("-check.md"))
    return str(Path(hits[0]).relative_to(ROOT)) if hits else None


def front_matter_skeletons() -> str:
    rows = []
    for f in sorted((ROOT / "scripts").glob("*.md")):
        if f.name.endswith("-check.md"):
            continue
        m = re.search(r"^skeleton:\s*(.+)$", f.read_text(encoding="utf-8"), re.M)
        rows.append(f"{f.name}: skeleton: {m.group(1) if m else '?'}")
    return "\n".join(rows)


def images_for(pattern: str, limit: int) -> list[Path]:
    return [Path(g) for g in sorted(glob.glob(str(ROOT / pattern)))[:limit]]


def call(models: list[str], prompt: str, images: list[Path], grounding: bool) -> str:
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        fail("GEMINI_API_KEY not set")
    parts: list[dict] = [{"text": prompt}]
    for im in images:
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(im.read_bytes()).decode()}})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"temperature": 0.7, "maxOutputTokens": 65000}}
    if grounding:
        body["tools"] = [{"google_search": {}}]
    last = ""
    for model in models:
        for attempt in range(4):
            r = requests.post(API.format(model=model), headers={"x-goog-api-key": key}, json=body, timeout=600)
            if r.status_code == 200:
                data = r.json()
                try:
                    text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
                except (KeyError, IndexError):
                    last = f"{model}: empty answer {json.dumps(data)[:300]}"
                    break
                if text.strip():
                    log(f"llm: {model} answered {len(text)} chars")
                    return text
                last = f"{model}: blank"
                break
            last = f"{model}: HTTP {r.status_code} {r.text[:300]}"
            log(f"llm: {last}")
            if r.status_code in (429, 500, 503):
                time.sleep(20 * (attempt + 1))
                continue
            break  # 400/403/404: try the next model
    fail(f"all Gemini models failed: {last}")
    return ""


def write_blocks(text: str, allowed: list[re.Pattern]) -> list[str]:
    written = []
    for path, content in BLOCK.findall(text):
        path = path.strip()
        if ".." in path or path.startswith("/") or not any(a.fullmatch(path) for a in allowed):
            log(f"llm: refused path {path}")
            continue
        dest = ROOT / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        content = re.sub(r"^```[a-z]*\n|\n```$", "", content.strip()) + "\n"
        if path.endswith(".json"):
            json.loads(content)  # raise early on broken JSON
        if path == "docs/learnings.md" and dest.exists():
            content = dest.read_text(encoding="utf-8").rstrip() + "\n" + content
        dest.write_text(content, encoding="utf-8")
        written.append(path)
    return written


def main() -> None:
    task_name, vid = sys.argv[1], sys.argv[2]
    slug = sys.argv[3] if len(sys.argv) > 3 else ""
    title = sys.argv[4] if len(sys.argv) > 4 else ""
    sub = lambda s: s.replace("{{ID}}", vid).replace("{{SLUG}}", slug).replace("{{TITLE}}", title)  # noqa: E731
    images: list[Path] = []
    grounding = False
    models = MODELS["default"]
    if task_name == "script":
        grounding, models = True, MODELS["script"]
        task = sub(read("prompts/script-gen.md"))
        allowed = [re.compile(rf"scripts/{vid}-{re.escape(slug)}(\.md|\.images\.json|-check\.md)")]
        topic = next((t for t in json.loads(read("topics.json"))["topics"] if t["id"] == vid), {})
        series = read("config/series.json")
        files = paste(["scripts/001-stellite.md", "scripts/001-stellite.images.json", "scripts/001-stellite-check.md",
                       "docs/learnings.md", "docs/script-structures.md"])
        files += f"\n\n##### skeleton lines of all existing scripts\n{front_matter_skeletons()}"
        files += f"\n\n##### topics.json entry for {vid}\n{json.dumps(topic, indent=1)}\n\n##### config/series.json\n{series}"
        prev_id = None
        for ser in json.loads(series)["series"]:
            if vid in ser["episodes"]:
                i = ser["episodes"].index(vid)
                prev_id = ser["episodes"][i - 1] if i > 0 else None
        if prev_id is None:  # not in a series: most recent finished episode
            done = [t for t in json.loads(read("topics.json"))["topics"] if t["status"] == "done"]
            prev_id = done[-1]["id"] if done else None
        p = one(f"scripts/{prev_id}-*.md") if prev_id else None
        if p:
            files += f"\n\n##### previous part/episode {prev_id} (for the series bridge)\n{read(p)[:9000]}"
        note = ("Use Google Search to verify every date, name and number before you write the check table; "
                "cite the real URLs you found. Remove or soften any claim you cannot confirm.")
    elif task_name == "shots":
        task = sub(read("prompts/shots-gen.md"))
        allowed = [re.compile(rf"scripts/{vid}\.shots\.json")]
        files = paste([f"out/{vid}/sentences.txt", f"out/{vid}/assets.txt", "samples/001-s1.shots.json", "docs/learnings.md"])
        images = images_for(f"out/{vid}/assets/page-*.jpg", 8)
        note = "Contact sheets of the licensed photos are attached as images in file-name order."
    elif task_name == "shorts":
        task = sub(read("prompts/shorts-pick.md").replace("{{LEGACY}}", os.environ.get("SHORTS_LEGACY", "")))
        allowed = [re.compile(rf"out/{vid}/shorts\.json")]
        s = one(f"scripts/{vid}-*.md")
        files = paste([f"out/{vid}/timeline.json"] + ([s] if s else []))
        note = "Check the 40 to 55 second arithmetic against the timeline numbers."
    elif task_name == "qa":
        task = sub(read("prompts/shots-qa.md"))
        allowed = [re.compile(rf"scripts/{vid}\.shots\.json"), re.compile(rf"out/{vid}/qa\.json"), re.compile(r"docs/learnings\.md")]
        files = paste([f"scripts/{vid}.shots.json", f"out/{vid}/shots-report.json", f"out/{vid}/assets.txt"])
        images = images_for(f"out/{vid}/qa/sheet-*.jpg", 60)  # every sheet: 12 shots each, episodes have 160 to 280 shots
        note = "The contact sheets out/<id>/qa/sheet-*.jpg are attached as images. Output the full corrected shots json."
    else:
        fail(f"unknown task {task_name}")
        return
    prompt = WRAPPER.format(search_note=note, allowed=", ".join(a.pattern for a in allowed), task=task, files=files)
    text = call(models, prompt, images, grounding)
    if task_name == "script":
        need = [f"scripts/{vid}-{slug}.md", f"scripts/{vid}-{slug}.images.json", f"scripts/{vid}-{slug}-check.md"]
        got = {m[0].strip() for m in BLOCK.findall(text)}
        if not all(n in got for n in need):  # nothing is written, so a rerun does not skip the task
            fail(f"script answer incomplete, missing {[n for n in need if n not in got]}")
    written = write_blocks(text, allowed)
    log(f"llm: wrote {written}")
    if not written:
        fail("model answered but no allowed file block was found")
    if task_name == "qa" and f"out/{vid}/qa.json" not in written:
        fail("qa.json missing")
    if task_name == "shots" and f"scripts/{vid}.shots.json" not in written:
        fail("shots json missing")


if __name__ == "__main__":
    main()
