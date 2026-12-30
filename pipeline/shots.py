"""Render v2: shot-based video. A new visual every 3 to 5 seconds (under 3.5 s in the opening 30 s), timed to the narration.

Shot types (from <script>.shots.json):
  illus    DeepInfra FLUX illustration (prepaid credit), one consistent style per episode
  photo    licensed Wikimedia Commons image by key (assets/<id>/<key>-n.*), optional lower-third label
  words    big keyword lines that appear one by one
  compare  two-column comparison card
  title    illustration background with a big title
  diagram  step-by-step mechanism drawing on cream paper, labels on the narrated sentences (pipeline/diagram.py)
  film     public-domain archive film clip, shown black and white: {"file": "<name from films.txt>", "start": <seconds>}
           from assets/<id>/films/ (pipeline/films.py), optional label
Motion: MOTION=parallax (default) gives illustrations and full-frame photos real 2.5D depth movement
(pipeline/motion.py, Depth Anything V2 Small on CPU); MOTION=kenburns keeps the old zoom/pan.
Illustrations use an AI video clip (out/<id>/ai/f<shot>.mp4, made by pipeline/aivideo.py on a RunPod GPU) when one exists.
Film shots play real footage. 0.5 s cross-dissolves, burned-in captions.

Usage:
  shots.py <id> sentences                 write out/<id>/sentences.txt for the shot director
  shots.py <id> frames  <shots.json>      stills + numbered review sheets in out/<id>/qa/ (no encoding)
  shots.py <id> render  <shots.json> [--out file.mp4] [--height 1080]
A shot starts on sentence index "s" (or the sentence starting with "at") and lasts until the next shot.
Photo shots name an exact asset "file" (or a "key", cycling its images).
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import math
import os
import subprocess
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

from common import ASSETS, OUT, ROOT, load_json, log, save_json, fail

W, H, FPS = 1920, 1080, 25
XF = 0.5
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
COST_PER_IMAGE = 0.009
# Audio standard (docs/audio.md). Every video uses these, nothing is set by hand:
VOICE_LUFS = -16          # narration normalised to -16 LUFS before mixing
MUSIC_UNDER_VOICE_DB = -10  # music bed sits 10 dB below the voice (same loudness scale)
DUCK_RATIO = 2.5          # gentle extra dip (about 3 to 4 dB) while the narrator speaks, back up in pauses
MASTER_LUFS = -14         # YouTube plays everything at about -14 LUFS, so we deliver there
MASTER_TP = -1.5          # true peak ceiling


def run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        fail(f"{' '.join(cmd[:6])}...: {r.stderr[-1200:]}")


def illus_path(vid: str, prompt: str, seed: int) -> Path:
    import hashlib
    return ASSETS / vid / "illus" / f"{hashlib.sha1(f'{prompt}|{seed}'.encode()).hexdigest()[:12]}.jpg"


def illustration(prompt: str, style: str, path: Path, seed: int, costs: list) -> Image.Image:
    if path.exists():
        return Image.open(path).convert("RGB")
    key = os.environ.get("DEEPINFRA_API_KEY")
    if not key:
        fail("DEEPINFRA_API_KEY missing for illustration shots")
    r = requests.post("https://api.deepinfra.com/v1/inference/black-forest-labs/FLUX-1-dev",
                      headers={"Authorization": f"Bearer {key}"},
                      json={"prompt": f"{prompt}. {style}", "width": 1344, "height": 768,
                            "num_inference_steps": 28, "seed": seed}, timeout=180)
    service, usd = "deepinfra", COST_PER_IMAGE
    if r.ok:
        img = Image.open(io.BytesIO(base64.b64decode(r.json()["images"][0].split(",", 1)[-1]))).convert("RGB")
    else:
        fal_key = os.environ.get("FAL_KEY")
        if r.status_code != 402 or not fal_key:
            fail(f"deepinfra {r.status_code}: {r.text[:200]}")
        # DeepInfra balance is empty: use the remaining prepaid fal.ai credit (FLUX dev, about 0.025 USD per image)
        log("deepinfra balance empty, illustrations via fal.ai")
        fr = requests.post("https://fal.run/fal-ai/flux/dev", headers={"Authorization": f"Key {fal_key}"},
                           json={"prompt": f"{prompt}. {style}", "image_size": {"width": 1344, "height": 768},
                                 "num_inference_steps": 28, "seed": seed, "num_images": 1}, timeout=180)
        if not fr.ok:
            fail(f"fal {fr.status_code}: {fr.text[:200]}")
        img = Image.open(io.BytesIO(requests.get(fr.json()["images"][0]["url"], timeout=60).content)).convert("RGB")
        service, usd = "fal", 0.025
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, quality=93)
    costs.append({"what": f"illustration {path.name}", "service": service, "usd_estimate": usd})
    return img


def cover(img: Image.Image) -> Image.Image:
    return ImageOps.fit(img, (W, H), Image.LANCZOS)


def photo_frame(src: Path) -> Image.Image:
    img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    img = ImageEnhance.Contrast(img).enhance(1.08)
    if abs(img.width / img.height - W / H) < 0.25:
        return cover(img)
    bg = cover(img).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H)), 0.5)
    fg = ImageOps.contain(img, (int(W * 0.96), int(H * 0.96)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg


def vignette(img: Image.Image, strength: float = 0.55) -> Image.Image:
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([-W * 0.15, -H * 0.2, W * 1.15, H * 1.2], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(160))
    dark = Image.blend(img, Image.new("RGB", (W, H)), strength)
    return Image.composite(img, dark, mask)


def label(img: Image.Image, text: str) -> Image.Image:
    img = img.copy()
    d = ImageDraw.Draw(img, "RGBA")
    f = ImageFont.truetype(BOLD, 46)
    tw = d.textlength(text, font=f)
    d.rectangle([70, 90, 70 + tw + 60, 170], fill=(15, 12, 10, 200))
    d.rectangle([70, 90, 80, 170], fill=(255, 190, 40, 255))
    d.text((105, 104), text, font=f, fill=(255, 255, 255))
    return img


def card_bg() -> Image.Image:
    img = Image.new("RGB", (W, H), (20, 17, 15))
    d = ImageDraw.Draw(img)
    for y in range(0, H, 3):
        d.line([(0, y), (W, y)], fill=(24 + (y % 9 == 0) * 4, 20, 17))
    return vignette(img, 0.6)


def centered(d: ImageDraw.ImageDraw, y: int, text: str, f, fill, x0: int = 0, x1: int = W) -> None:
    tw = d.textlength(text, font=f)
    d.text((x0 + (x1 - x0 - tw) / 2, y), text, font=f, fill=fill, stroke_width=4, stroke_fill=(0, 0, 0))


def words_frames(lines: list[str]) -> list[Image.Image]:
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    size = 120
    while size > 50 and max(probe.textlength(l, font=ImageFont.truetype(BOLD, size)) for l in lines) > W - 200:
        size -= 6
    f = ImageFont.truetype(BOLD, size)
    out = []
    for k in range(1, len(lines) + 1):
        img = card_bg()
        d = ImageDraw.Draw(img)
        y = (H - len(lines) * 160) // 2
        for i, ln in enumerate(lines[:k]):
            centered(d, y, ln, f, (255, 200, 40) if i == k - 1 else (235, 230, 220))
            y += 160
        out.append(img)
    return out


def wrap_fit(d: ImageDraw.ImageDraw, text: str, size: int, width: int, max_lines: int,
             height: int) -> tuple[list[str], int]:
    """Largest size (down to 34) at which the text fits the box in at most max_lines lines."""
    while True:
        f = ImageFont.truetype(BOLD, size)
        lines: list[str] = []
        for w in text.split():
            if lines and d.textlength(f"{lines[-1]} {w}", font=f) <= width:
                lines[-1] = f"{lines[-1]} {w}"
            else:
                lines.append(w)
        fits = len(lines) <= max_lines and len(lines) * size * 1.2 <= height
        if size <= 34 or (fits and all(d.textlength(x, font=f) <= width for x in lines)):
            return lines, size
        size -= 4


def compare_frame(title: str, left: list[str], right: list[str]) -> Image.Image:
    img = card_bg()
    d = ImageDraw.Draw(img)
    lines, size = wrap_fit(d, title, 84, W - 160, 2, 200)
    for k, line in enumerate(lines):
        centered(d, 150 - (len(lines) - 1) * size // 2 + k * int(size * 1.15), line, ImageFont.truetype(BOLD, size), (235, 230, 220))
    d.line([(W // 2, 330), (W // 2, 900)], fill=(90, 80, 70), width=4)
    col = W // 2 - 120
    for side, x0, color in ((left, 0, (230, 80, 50)), (right, W // 2, (255, 200, 40))):
        y = 390
        for text, start, fill, max_lines, height in ((side[0], 64, (200, 200, 200), 2, 160),
                                                     (side[1], 150, color, 4, 420)):
            lines, size = wrap_fit(d, text, start, col, max_lines, height)
            for line in lines:
                centered(d, y, line, ImageFont.truetype(BOLD, size), fill, x0, x0 + W // 2)
                y += int(size * 1.2)
            y += 60
    return img


def title_frame(bg: Image.Image, text: str) -> Image.Image:
    img = vignette(ImageEnhance.Brightness(cover(bg)).enhance(0.6), 0.5)
    d = ImageDraw.Draw(img)
    size = 110
    while size > 50 and d.textlength(text, font=ImageFont.truetype(SERIF_BOLD, size)) > W - 160:
        size -= 6
    centered(d, H // 2 - size // 2, text, ImageFont.truetype(SERIF_BOLD, size), (255, 255, 255))
    return img


def reframe(src: Path, j: int, dst: Path) -> None:
    """Punch-in on a different part of the same picture, so a long sentence still gets a new view."""
    img = Image.open(src)
    focus = [(0.5, 0.42), (0.3, 0.5), (0.7, 0.5), (0.5, 0.6)][j % 4]
    cw, ch = int(W * 0.72), int(H * 0.72)
    x = int(min(max(focus[0] * W - cw / 2, 0), W - cw))
    y = int(min(max(focus[1] * H - ch / 2, 0), H - ch))
    img.crop((x, y, x + cw, y + ch)).resize((W, H), Image.LANCZOS).save(dst, quality=92)


def card_variant(src: Path, j: int, dst: Path) -> None:
    """A gentle new view of a text card (pull back or slight push in) that keeps every word readable."""
    img = Image.open(src)
    if j % 2:
        bg = card_bg()
        small = img.resize((int(W * 0.88), int(H * 0.88)), Image.LANCZOS)
        bg.paste(small, ((W - small.width) // 2, (H - small.height) // 2))
        bg.save(dst, quality=92)
    else:
        cw, ch = int(W / 1.05), int(H / 1.05)
        x, y = (W - cw) // 2, (H - ch) // 2
        img.crop((x, y, x + cw, y + ch)).resize((W, H), Image.LANCZOS).save(dst, quality=92)


MOVES = {
    "in": ("1+0.12*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    "out": ("1.12-0.12*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    "right": ("1.10", "(iw-iw/zoom)*on/{n}", "ih/2-(ih/zoom/2)"),
    "left": ("1.10", "(iw-iw/zoom)*(1-on/{n})", "ih/2-(ih/zoom/2)"),
    "still": ("1.0", "0", "0"),
    # emphasis (2026-12-17): fast push-in from 1.00 to 1.15 in 0.6 s, then hold, on the shot under a key sentence
    "punch": ("min(1.15,1+0.15*on/15)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
}

# Emphasis beats (Murat 2026-12-17, the "dopamine" retention pack): the shot list names a few key sentences in
# "beats" (sentence indexes). On each the music bed drops out for BEAT_SECONDS just as the line starts and the
# burned-in caption turns the accent colour. Shots with "punch": true get the fast push-in above.
BEAT_SECONDS = 0.8
BEAT_LEAD = 0.15            # the music stops this long before the line, so the silence is heard
BEAT_RAMP = 0.06            # short ramps so the cut does not click
BEAT_COLOUR = "#E08A2C"     # caption accent (thumbnail accent family, brighter for video)
MAX_BEATS_PER_MIN = 1.0
MIN_BEAT_GAP = 40.0


def beat_times(spec: dict, sents: list[dict], duration: float) -> list[tuple[float, float, int]]:
    """Validated beats: existing sentences, at least MIN_BEAT_GAP apart, at most one a minute on average."""
    out: list[tuple[float, float, int]] = []
    cap = max(1, int(duration / 60 * MAX_BEATS_PER_MIN))
    for k in sorted({int(x) for x in spec.get("beats", []) if str(x).lstrip("-").isdigit()}):
        if not 0 <= k < len(sents):
            log(f"beat {k}: no such sentence, skipped")
            continue
        a = max(0.0, sents[k]["start"] - BEAT_LEAD)
        if out and a - out[-1][0] < MIN_BEAT_GAP:
            log(f"beat {k}: under {MIN_BEAT_GAP:.0f} s after the previous one, skipped")
            continue
        out.append((a, min(duration, a + BEAT_SECONDS), k))
    if len(out) > cap:
        log(f"beats: {len(out)} given, keeping the first {cap} (at most {MAX_BEATS_PER_MIN:g} a minute)")
        out = out[:cap]
    return out


def music_gain_expr(beats: list[tuple[float, float, int]]) -> str:
    """ffmpeg volume expression: 1 everywhere, 0 inside each beat, with BEAT_RAMP ramps."""
    if not beats:
        return "1"
    r = BEAT_RAMP
    dips = "+".join(f"clip(min((t-{a - r:.3f})/{r},({b + r:.3f}-t)/{r}),0,1)" for a, b, _ in beats)
    return f"max(0,1-({dips}))"


def accent_srt(src: Path, dst: Path, beats: list[tuple[float, float, int]], sents: list[dict]) -> Path:
    """Copy of the captions where the cues of beat sentences are drawn in the accent colour (burn-in only)."""
    if not beats or not src.exists():
        return src
    spans = [(sents[k]["start"] - 0.05, sents[k]["end"] + 0.05) for _, _, k in beats]

    def secs(ts: str) -> float:
        h, m, rest = ts.strip().split(":")
        sec, ms = rest.split(",")
        return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000

    blocks = src.read_text(encoding="utf-8").strip().split("\n\n")
    out = []
    for b in blocks:
        lines = b.splitlines()
        if len(lines) >= 3 and "-->" in lines[1]:
            t0, t1 = (secs(x) for x in lines[1].split("-->"))
            if any(t0 >= a and t1 <= z for a, z in spans):
                lines = lines[:2] + [f'<font color="{BEAT_COLOUR}">{x}</font>' for x in lines[2:]]
        out.append("\n".join(lines))
    dst.write_text("\n\n".join(out) + "\n", encoding="utf-8")
    return dst


MOTION = os.environ.get("MOTION", "parallax")


def film_clip(src: str, start: float, seconds: float, dst: Path) -> None:
    """Real archive footage: cover-crop to 16:9, light grade and grain so mixed sources match."""
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
          f"hue=s=0,eq=contrast=1.06,noise=alls=6:allf=t,format=yuv420p")   # black and white (Murat 2026-12-22)
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-i", src, "-t", f"{seconds:.3f}",
         "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), str(dst)])


def ai_clip(src: Path, offset: float, seconds: float, dst: Path) -> None:
    """AI video clip fitted to the shot: slowed up to 1.5x if short, last frame held beyond that."""
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         str(src)], text=True).strip())
    avail = max(0.5, dur - offset)
    slow = min(1.5, max(1.0, seconds / avail))
    vf = (f"setpts={slow:.4f}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
          f"tpad=stop_mode=clone:stop_duration={max(0.0, seconds):.2f},format=yuv420p")
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{offset:.2f}", "-i", str(src), "-vf", vf, "-t", f"{seconds:.3f}",
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), str(dst)])


def shot_clip(s: dict, frame: Path, seconds: float, move: str, dst: Path, offset: float = 0.0, vid: str = "") -> None:
    ai = OUT / vid / "ai" / f"f{s.get('_idx', 0):03d}.mp4" if vid and s.get("type") == "illus" and not s.get("_noai") else None
    if ai is not None and ai.exists():
        return ai_clip(ai, offset, seconds, dst)
    if s.get("type") == "diagram" and "_step" in s:
        import diagram
        if diagram.render_clip(s, s["_step"], s["_starts"], offset, seconds, dst, FPS):
            return
    if s.get("_film"):
        film_clip(s["_film"], float(s.get("start", 0)) + offset, seconds, dst)
    elif MOTION == "parallax" and s.get("_depth") and move not in ("still", "punch"):
        import motion
        motion.render(str(frame), str(dst), seconds, {"out": "in", "in": "in"}.get(move, move), W, H, FPS)
    else:
        clip(frame, seconds, move, dst)


def clip(frame: Path, seconds: float, move: str, dst: Path) -> None:
    n = max(2, int(round(seconds * FPS)))
    z, x, y = (m.format(n=n) for m in MOVES.get(move, MOVES["in"]))
    vf = (f"scale={W * 2}:{H * 2},zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS},format=yuv420p")
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(frame), "-vf", vf,
         "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), str(dst)])


# Pace (competitor study 2026-12-04: breakout channels cut every 3 to 4.5 s, we averaged ~7 s with a
# 19 s static opening). No visual stays longer than these; the opening hook is cut faster still.
MAX_SHOT_SECONDS = 6.0
MAX_CARD_SECONDS = 8.0
NO_CARD_SECONDS = 40.0      # no words or title card starts before this (2026-12-30, docs/retention-findings.md)
HOOK_SECONDS = 30.0         # the first 30 s of the episode
DIAGRAM_MAX_STEP = 20.0     # a diagram build step may hold this long (the next step adds a part and a label)
HOOK_MAX_SHOT = 3.5         # no picture in the hook stays longer than this
REFRAME_STEP = 4.5          # long shots are split into punch-in reframes about this long
HOOK_REFRAME_STEP = 3.0
MAX_FILE_REUSE = 2
REPORT_REUSE = 4 if (ROOT / "config" / "no-ai-images").exists() else MAX_FILE_REUSE   # zero-cost mode: photos are scarce, gate tolerates 4 uses
SEGMENT = 15                # clips cross-dissolved per segment, segments are joined with a cut


def drop_opening_cards(spec: dict, sents: list[dict]) -> int:
    """Remove words and title cards that start in the opening, so the picture before them runs on (reframed)."""
    keep = [s for i, s in enumerate(spec["shots"])
            if i == 0 or s["type"] not in ("words", "title") or sents[int(s["s"])]["start"] >= NO_CARD_SECONDS]
    dropped = len(spec["shots"]) - len(keep)
    spec["shots"] = keep
    return dropped


def timing(spec: dict, sents: list[dict], duration: float) -> tuple[list[float], list[float]]:
    starts, si = [], 0
    for i, s in enumerate(spec["shots"]):
        if "s" in s:
            si = int(s["s"])
            if si >= len(sents):
                fail(f"shot {i + 1}: sentence {si} does not exist")
        else:
            while si < len(sents) and not sents[si]["text"].startswith(s["at"]):
                si += 1
            if si == len(sents):
                fail(f"shot {i + 1}: no sentence starts with '{s['at']}'")
        starts.append(0.0 if i == 0 else sents[si]["start"])
    for k in range(1, len(starts)):
        if starts[k] <= starts[k - 1]:
            fail(f"shot {k + 1} does not start after shot {k} (check sentence order)")
    return starts, starts[1:] + [duration]


def frames_for(vid: str, i: int, s: dict, spec: dict, used: dict, costs: list) -> list[Image.Image]:
    t = s["type"]
    seed = int(s.get("seed", 2000 + i))
    if t == "title" and s.get("bg_file"):
        img = Image.open(ASSETS / vid / s["bg_file"]).convert("RGB")
        frames = [title_frame(cover(img), s["text"])]
        s["_depth"] = False
    elif t in ("illus", "title"):
        img = illustration(s["prompt"], spec["style"], illus_path(vid, s["prompt"], seed), seed, costs)
        frames = [cover(img)] if t == "illus" else [title_frame(img, s["text"])]
        s["_depth"] = t == "illus"
    elif t == "photo":
        if s.get("file"):
            f = ASSETS / vid / s["file"]
            if not f.exists():   # tolerate a wrong extension (lathe-1.jpg vs lathe-1.png)
                alt = sorted((ASSETS / vid).glob(f"{Path(s['file']).stem}.*"))
                if not alt:
                    fail(f"shot {i + 1}: asset {s['file']} missing")
                f = alt[0]
        else:
            files = sorted((ASSETS / vid).glob(f"{s['key']}-*"))
            if not files:
                fail(f"shot {i + 1}: no images for key {s['key']}")
            f = files[used.get(s["key"], 0) % len(files)]
            used[s["key"]] = used.get(s["key"], 0) + 1
        frames = [photo_frame(f)]
        s["_file"] = f.name
        with Image.open(f) as im:
            w0, h0 = ImageOps.exif_transpose(im).size
        s["_depth"] = abs(w0 / h0 - W / H) < 0.25      # pillarboxed portraits keep the plain zoom
    elif t == "film":
        f = ASSETS / vid / "films" / s["file"]
        if not f.exists():
            fail(f"shot {i + 1}: film {s['file']} missing in assets/{vid}/films/")
        still = OUT / vid / "shots" / f"film-{i + 1:03d}.jpg"
        still.parent.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{float(s.get('start', 0)) + 1:.2f}", "-i", str(f),
             "-frames:v", "1", str(still)])
        frames = [ImageOps.grayscale(cover(Image.open(still).convert("RGB"))).convert("RGB")]
        s["_film"] = str(f)
        try:
            s["_dur"] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                       "-of", "csv=p=0", str(f)], text=True).strip())
        except Exception:
            pass
        s["_file"] = f"{f.name}@{int(float(s.get('start', 0)))}"
    elif t == "words":
        frames = words_frames(s["lines"])
    elif t == "compare":
        frames = [compare_frame(s["title"], s["left"], s["right"])]
    elif t == "diagram":
        import diagram
        frames = diagram.frames(s)
        s["_depth"] = False
    else:
        fail(f"shot {i + 1}: unknown shot type {t}")
    if s.get("label"):
        frames = [label(f, s["label"]) for f in frames]
        s["_depth"] = False                          # a warped lower-third would wobble
    return frames


def review_sheets(vid: str, items: list[tuple[int, Path, str, str]]) -> None:
    """Numbered tiles (shot number, type, narration) for the visual QA pass."""
    qa = OUT / vid / "qa"
    qa.mkdir(parents=True, exist_ok=True)
    for old in qa.glob("sheet-*.jpg"):
        old.unlink()
    tw, th, cols, per = 480, 270, 3, 12
    f1, f2 = ImageFont.truetype(BOLD, 26), ImageFont.truetype(BOLD, 15)
    for n in range(0, len(items), per):
        chunk = items[n:n + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 70)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        for k, (idx, path, typ, text) in enumerate(chunk):
            x, y = (k % cols) * tw, (k // cols) * (th + 70)
            sheet.paste(Image.open(path).resize((tw - 6, th - 6)), (x + 3, y + 3))
            d.rectangle([x + 3, y + 3, x + 110, y + 40], fill=(0, 0, 0))
            d.text((x + 10, y + 8), f"#{idx} {typ[:5]}", font=f1, fill=(255, 210, 60))
            words = text if len(text) < 120 else text[:117] + "..."
            d.text((x + 6, y + th + 2), "\n".join([words[j:j + 58] for j in range(0, len(words), 58)][:3]),
                   font=f2, fill=(220, 220, 220))
        sheet.save(qa / f"sheet-{n // per + 1:02d}.jpg", quality=80)


def report(vid: str, plan: list) -> dict:
    long_shots = [i + 1 for i, (s, a, b, _) in enumerate(plan)
                  if b - a > (DIAGRAM_MAX_STEP if s["type"] == "diagram"
                              else MAX_CARD_SECONDS if s["type"] in ("words", "compare", "title")
                              else HOOK_MAX_SHOT if a < HOOK_SECONDS else MAX_SHOT_SECONDS) + 0.05]
    files: dict[str, int] = {}
    seen = set()
    plan_shots = {s.get("_idx", id(s)) if s["type"] == "diagram" else id(s): s for s, _, _, _ in plan}
    for s, _, _, _ in plan:
        if s.get("_file") and id(s) not in seen:
            seen.add(id(s))
            files[s["_file"]] = files.get(s["_file"], 0) + 1
    reused = {f: c for f, c in files.items() if c > REPORT_REUSE}
    types: dict[str, int] = {}
    for s in plan_shots.values():
        types[s["type"]] = types.get(s["type"], 0) + 1
    rep = {"shots": len(plan), "average_seconds": round((plan[-1][2] - plan[0][1]) / len(plan), 2),
           "longest_seconds": round(max(b - a for _, a, b, _ in plan), 2),
           "too_long": long_shots, "reused_too_often": reused, "types": types,
           "card_share": round((types.get("words", 0) + types.get("compare", 0)) / max(1, sum(types.values())), 2)}
    save_json(OUT / vid / "shots-report.json", rep)
    log(f"visual changes: {rep['shots']}, average {rep['average_seconds']}s, longest {rep['longest_seconds']}s, "
        f"too long {long_shots or 'none'}, overused {reused or 'none'}, types {types}, cards {rep['card_share']:.0%}")
    return rep


def write_sentences(vid: str) -> None:
    tl = load_json(OUT / vid / "timeline.json")
    lines = [f"{i}\t{s['start']:.1f}s\t{s['end'] - s['start']:.1f}s\tsection {s['section']}\t{s['text']}"
             for i, s in enumerate(tl["sentences"])]
    (OUT / vid / "sentences.txt").write_text("index\tstart\tlength\tsection\ttext\n" + "\n".join(lines) + "\n")
    log(f"{len(lines)} sentences, {tl['duration'] / 60:.1f} min -> out/{vid}/sentences.txt")


NO_AI_FLAG = ROOT / "config" / "no-ai-images"   # file present = zero-cost mode: no paid image generation


CF_PER_EPISODE = int(os.environ.get("CF_IMAGES_PER_EPISODE", "150"))   # upper bound; cf_budget keeps the day inside the free share


def cf_generate(prompt: str, style: str, path: Path) -> bool:
    """Free gap-fill picture: Cloudflare Workers AI FLUX-1-schnell (secrets CLOUDFLARE_API_TOKEN and
    CLOUDFLARE_ACCOUNT_ID). False when not configured or the daily free allowance is used up."""
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    if not token or not account:
        return False
    import cf_budget
    if not cf_budget.reserve("flux-1-schnell", kind="fill"):
        return False
    try:
        r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/@cf/black-forest-labs/flux-1-schnell",
                          headers={"Authorization": f"Bearer {token}"},
                          json={"prompt": f"{prompt}. {style}"[:2000], "steps": 4}, timeout=180)
        if not r.ok:
            log(f"cloudflare image refused {r.status_code}: {r.text[:160]}")
            return False
        data = r.json()
        raw = (data.get("result") or data).get("image")
        img = Image.open(io.BytesIO(base64.b64decode(raw))).convert("RGB")
    except Exception as e:  # noqa: BLE001 - any failure just means this shot becomes a photo
        log(f"cloudflare image failed: {e}")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, quality=93)
    return True


def no_ai_spec(vid: str, spec: dict, spec_path: Path) -> dict:
    """Zero-cost mode: every illustration shot that is not already generated becomes a licensed photo shot
    (best keyword match between the prompt and the image keys, least-used file first). Written back to the spec
    so frames and render agree. Idempotent."""
    import re
    files = sorted(p.name for p in (ASSETS / vid).glob("*") if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not files:
        fail(f"no licensed images in assets/{vid} for zero-cost mode")
    usage = {f: 0 for f in files}
    for sh in spec["shots"]:
        if sh["type"] == "photo" and sh.get("file") in usage:
            usage[sh["file"]] += 1
    changed = 0
    cf_left = CF_PER_EPISODE
    cands = [i for i, sh in enumerate(spec["shots"]) if sh["type"] in ("illus", "title") and not sh.get("bg_file")
             and not illus_path(vid, sh["prompt"], int(sh.get("seed", 2000 + i))).exists()]
    # spread the free picture budget evenly over the episode (title shot always gets one)
    step = max(1, -(-len(cands) // max(cf_left, 1)))
    cf_pick = {i for n, i in enumerate(cands) if n % step == 0 or spec["shots"][i]["type"] == "title"}
    for i, sh in enumerate(spec["shots"]):
        if sh["type"] not in ("illus", "title") or sh.get("bg_file"):
            continue
        seed = int(sh.get("seed", 2000 + i))
        if illus_path(vid, sh["prompt"], seed).exists():
            continue
        if i in cf_pick and cf_left > 0 and cf_generate(sh["prompt"], spec.get("style", ""), illus_path(vid, sh["prompt"], seed)):
            cf_left -= 1
            continue
        if i in cf_pick:
            cf_left = 0   # allowance gone or not configured: stop calling, the rest become photos
        words = [w for w in re.findall(r"[a-z]+", sh["prompt"].lower()) if len(w) > 3]

        def score(f: str) -> tuple:
            key = f.rsplit("-", 1)[0]
            hit = any(w.startswith(key[:5]) or key.startswith(w[:5]) for w in words)
            return (usage[f] >= MAX_FILE_REUSE, not hit, usage[f], f)

        f = min(files, key=score)
        usage[f] += 1
        changed += 1
        if sh["type"] == "title":
            sh["bg_file"] = f
        else:
            new = {k: v for k, v in sh.items() if k in ("s", "at", "move")}
            new.update(type="photo", file=f)
            sh.clear()
            sh.update(new)
    if changed:
        save_json(spec_path, spec)
        log(f"zero-cost mode: {changed} illustration shots replaced by licensed photos")
    return spec


def film_spec(vid: str, spec: dict, starts: list[float], ends: list[float]) -> None:
    """Moving footage fallback: photo shots that would repeat a picture too often, plus every 4th photo shot,
    become film shots cut from assets/<id>/films/ (distinct segments, round robin). In memory only, deterministic.
    No films on disk = nothing changes (Ken Burns stills)."""
    if (OUT / vid / "assets" / "films.txt").exists() or any(x["type"] == "film" for x in spec["shots"]):
        return                      # the picture editor saw the footage and chose; no random inserts
    fdir = ASSETS / vid / "films"
    films = sorted(p for p in fdir.glob("*") if p.is_file()) if fdir.exists() else []
    if not films:
        return
    dur = {}
    for f in films:
        try:
            d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                               "-of", "csv=p=0", str(f)], text=True).strip())
        except Exception:
            continue
        if d > 20:
            dur[f.name] = d
    if not dur:
        return
    names = sorted(dur)
    cursor = {n: min(12.0, dur[n] * 0.1) for n in names}   # skip leaders
    seen: dict[str, int] = {}
    n_film, k, turn = 0, 0, 0
    for i, sh in enumerate(spec["shots"]):
        if sh["type"] != "photo" or not sh.get("file"):
            continue
        length = ends[i] - starts[i]
        hook = starts[i] < HOOK_SECONDS
        if length > (HOOK_MAX_SHOT if hook else MAX_SHOT_SECONDS) or length < 1.5:
            continue
        seen[sh["file"]] = seen.get(sh["file"], 0) + 1
        k += 1
        if seen[sh["file"]] <= MAX_FILE_REUSE and k % 4:
            continue
        for _ in range(len(names)):
            n = names[turn % len(names)]
            turn += 1
            if cursor[n] + length + 1 >= dur[n] - 5:
                cursor[n] = 8.0 + 0.37 * (turn % 7)      # wrap: a different stretch of the same film
            if cursor[n] + length + 1 < dur[n] - 5:
                sh.update(type="film", file=n, start=round(cursor[n], 2))
                cursor[n] += length + 0.6
                n_film += 1
                break
    log(f"film shots: {n_film} of {len(spec['shots'])} (from {len(names)} films)")


def build(vid: str, spec_path: Path, encode: bool, out: Path | None, height: int) -> None:
    spec = load_json(spec_path)
    early = load_json(OUT / vid / "timeline.json").get("sentences")
    if early and (dropped := drop_opening_cards(spec, early)):
        save_json(spec_path, spec)   # saved, so shot numbers in the review sheets match the file
        log(f"opening: dropped {dropped} words/title card(s) before {NO_CARD_SECONDS:.0f} s")
    if NO_AI_FLAG.exists():
        spec = no_ai_spec(vid, spec, spec_path)
    tl = load_json(OUT / vid / "timeline.json")
    sents = tl.get("sentences") or fail("timeline has no sentence timings (rerun tts.py)")
    duration = tl["duration"]
    starts, ends = timing(spec, sents, duration)
    film_spec(vid, spec, starts, ends)
    work = OUT / vid / "shots"
    work.mkdir(parents=True, exist_ok=True)
    costs_file = OUT / vid / "costs.json"
    costs = load_json(costs_file, {"items": []})
    used: dict[str, int] = {}
    review: list[tuple[int, Path, str, str]] = []
    sent_at = {round(x["start"], 3): x["text"] for x in sents}
    plan = []
    for i, (s, a, b) in enumerate(zip(spec["shots"], starts, ends)):
        frames = frames_for(vid, i, s, spec, used, costs["items"])
        paths = []
        for j, fr in enumerate(frames):
            p = work / f"f{i + 1:03d}-{j}.jpg"
            fr.save(p, quality=92)
            paths.append(p)
        s["_idx"], s["_a0"] = i + 1, a
        review.append((i + 1, paths[-1], s["type"], sent_at.get(round(a, 3), sents[0]["text"] if i == 0 else "")))
        plan.append((s, a, b, paths))
    costs["total_usd_estimate"] = round(sum(c["usd_estimate"] for c in costs["items"]), 3)
    save_json(costs_file, costs)
    review_sheets(vid, review)
    # long photo or illustration shots get punch-in reframes so the picture changes every ~4.5 s
    # (every ~3 s inside the opening hook)
    expanded = []
    for i, (s, a, b, paths) in enumerate(plan):
        hook = a < HOOK_SECONDS
        has_ai = s["type"] == "illus" and (OUT / vid / "ai" / f"f{i + 1:03d}.mp4").exists()
        if has_ai and b - a <= (HOOK_MAX_SHOT if hook else MAX_SHOT_SECONDS):
            expanded.append((s, a, b, paths))   # short AI clip: it already moves
        elif has_ai:
            # long AI shot: first piece plays the AI clip, later pieces are punch-in reframes of its still
            # (a held last frame would count as a static picture and fail the pace gate)
            k = math.ceil((b - a) / (HOOK_REFRAME_STEP if hook else REFRAME_STEP))
            step = (b - a) / k
            for j in range(k):
                if j == 0:
                    expanded.append((s, a, a + step, paths))
                else:
                    p = work / f"f{i + 1:03d}-r{j}.jpg"
                    reframe(paths[0], j, p)
                    expanded.append(({**s, "_noai": True}, a + j * step, a + (j + 1) * step, [p]))
        elif s["type"] in ("photo", "illus") and b - a > (HOOK_MAX_SHOT if hook else MAX_SHOT_SECONDS):
            k = math.ceil((b - a) / (HOOK_REFRAME_STEP if hook else REFRAME_STEP))
            step = (b - a) / k
            for j in range(k):
                p = paths[0]
                if j:
                    p = work / f"f{i + 1:03d}-r{j}.jpg"
                    reframe(paths[0], j, p)
                expanded.append((s, a + j * step, a + (j + 1) * step, [p]))
        elif s["type"] == "film" and b - a > (HOOK_MAX_SHOT if hook else MAX_SHOT_SECONDS):
            k = math.ceil((b - a) / (HOOK_REFRAME_STEP if hook else REFRAME_STEP))
            step = (b - a) / k
            for j in range(k):      # each piece jumps to a different stretch of the film: a real cut, not a continuation
                room = max(1.0, float(s.get("_dur", 600)) - step - 6.0)
                piece = {**s, "start": round((float(s.get("start", 0)) + j * 9.0) % room, 2), "_a0": a + j * step}
                piece["_file"] = f"{Path(s['_film']).name}@{int(piece['start'])}"
                expanded.append((piece, a + j * step, a + (j + 1) * step, paths))
        elif s["type"] == "diagram":
            # one clip per build step, each step starts on the sentence that names its part; the 0.5 s
            # cross-dissolve between steps fades the new part and label in. Steps replace the 6 s shot limit.
            import diagram
            try:
                st_starts = diagram.step_starts(s, sents, a, b)
            except ValueError as e:
                fail(f"shot {i + 1}: {e}")
            for j, p in enumerate(paths):
                end = st_starts[j + 1] if j + 1 < len(st_starts) else b
                piece = {**s, "_step": j, "_starts": [x - a for x in st_starts], "_a0": a}
                expanded.append((piece, st_starts[j], end, [p]))
        elif s["type"] in ("words", "compare", "title") and b - a > MAX_CARD_SECONDS:
            # long cards change view (pull back / push in) so the screen never holds still past the limit
            k = math.ceil((b - a) / 6.0)
            step = (b - a) / k
            for j in range(k):
                ps = paths
                if j:
                    p = work / f"f{i + 1:03d}-c{j}.jpg"
                    card_variant(paths[-1], j, p)
                    ps = [p]
                expanded.append((s, a + j * step, a + (j + 1) * step, ps))
        else:
            expanded.append((s, a, b, paths))
    plan = expanded
    report(vid, plan)
    tw, th, cols = 320, 180, 8
    rows = (len(review) + cols - 1) // cols
    cs = Image.new("RGB", (cols * tw, rows * th))
    for k, (_, p, _, _) in enumerate(review):
        cs.paste(Image.open(p).resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    cs.save(OUT / vid / "shots-preview.jpg", quality=80)
    if not encode:
        log(f"frames ready: {len(plan)} shots, review sheets in out/{vid}/qa/, illustrations ${costs['total_usd_estimate']}")
        return

    # clips: inside a segment each clip carries a 0.5 s tail for the cross-dissolve, the last one does not
    segs: list[Path] = []
    for g in range(0, len(plan), SEGMENT):
        group = plan[g:g + SEGMENT]
        clips, offs = [], []
        g0 = group[0][1]
        for k, (s, a, b, paths) in enumerate(group):
            tail = XF if k < len(group) - 1 else 0
            length = b - a + tail
            parts = []
            for j, p in enumerate(paths):
                c = work / f"c{g + k + 1:03d}-{j}.mp4"
                move = "still" if s["type"] in ("words", "compare", "diagram") else s.get("move", ["in", "right", "out", "left"][(g + k) % 4])
                if s.get("punch") and j == 0 and abs(a - s.get("_a0", a)) < 0.01:
                    move = "punch"      # only the first piece of a split shot, so the push-in lands on the key line
                shot_clip(s, p, length / len(paths), move, c, offset=(a - s.get("_a0", a)) + j * length / len(paths), vid=vid)
                parts.append(c)
            if len(parts) > 1:
                lst = work / f"c{g + k + 1:03d}.txt"
                lst.write_text("".join(f"file '{x.name}'\n" for x in parts))
                c = work / f"c{g + k + 1:03d}.mp4"
                run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(c)])
                parts = [c]
            clips.append(parts[0])
            offs.append(a - g0)
        seg = work / f"seg{g // SEGMENT + 1:03d}.mp4"
        if len(clips) == 1:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clips[0]), "-c", "copy", str(seg)])
        else:
            inputs, filt, last = [], [], "0:v"
            for c in clips:
                inputs += ["-i", str(c)]
            for k in range(1, len(clips)):
                filt.append(f"[{last}][{k}:v]xfade=transition=fade:duration={XF}:offset={offs[k]:.3f}[x{k}]")
                last = f"x{k}"
            run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt),
                 "-map", f"[{last}]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS), str(seg)])
        segs.append(seg)
        log(f"segment {g // SEGMENT + 1}: shots {g + 1}-{g + len(group)}")
    lst = work / "segments.txt"
    lst.write_text("".join(f"file '{x.name}'\n" for x in segs))
    joined = work / "joined.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)])

    srt = OUT / vid / f"{vid}.srt"
    beats = beat_times(spec, sents, duration)
    burn = accent_srt(srt, work / "captions-accent.srt", beats, sents)
    if beats:
        log(f"emphasis beats at {', '.join(f'{a:.1f}s' for a, _, _ in beats)}; "
            f"punch-ins: {sum(1 for x in spec['shots'] if x.get('punch'))}")
    style = ("FontName=DejaVu Sans,Bold=1,FontSize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
             "BackColour=&H80000000,BorderStyle=4,Outline=1,Shadow=0,MarginV=38")
    filt = [f"[0:v]subtitles={burn}:force_style='{style}'" + (f",scale=-2:{height}" if height != H else "") + "[vout]"]
    audio_in = ["-i", str(OUT / vid / "narration.wav")]
    amap = "1:a"
    music = load_json(OUT / vid / "music.json", {})
    if music and Path(music["file"]).exists():
        audio_in += ["-stream_loop", "-1", "-i", music["file"]]
        filt.append(f"[2:a]atrim=0:{duration:.2f},afade=t=in:d=4,afade=t=out:st={max(0, duration - 6):.2f}:d=6,"
                    f"aresample=48000,aformat=channel_layouts=mono,loudnorm=I={VOICE_LUFS}:TP=-2:LRA=11,"
                    f"volume={MUSIC_UNDER_VOICE_DB}dB,volume='{music_gain_expr(beats)}':eval=frame[m]")
        filt.append(f"[1:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I={VOICE_LUFS}:TP=-2:LRA=11,asplit[n1][n2]")
        filt.append(f"[m][n2]sidechaincompress=threshold=0.05:ratio={DUCK_RATIO}:attack=60:release=900[md]")
        filt.append(f"[n1][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I={MASTER_LUFS}:TP={MASTER_TP}:LRA=11,"
                    f"aresample=48000[aout]")
        amap = "[aout]"
        log(f"music bed: {music['title']}")
    else:
        filt.append(f"[1:a]loudnorm=I={MASTER_LUFS}:TP={MASTER_TP}:LRA=11,aresample=48000[aout]")
        amap = "[aout]"
    out = out or OUT / f"{vid}-v2.mp4"
    extra, smap = [], []
    if height == H and srt.exists():          # also keep soft subtitles (YouTube gets the .srt separately too)
        extra = ["-i", str(srt)]
        smap = ["-map", f"{1 + audio_in.count('-i')}:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), *audio_in, *extra,
           "-filter_complex", ";".join(filt), "-map", "[vout]", "-map", amap, *smap,
           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "192k",
           "-t", f"{duration:.3f}", "-movflags", "+faststart", str(out)]
    run(cmd)
    log(f"v2 render {out.name}: {len(plan)} shots, illustrations ${costs['total_usd_estimate']}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("mode", choices=["sentences", "frames", "render"])
    ap.add_argument("shots", nargs="?")
    ap.add_argument("--out", default="")
    ap.add_argument("--height", type=int, default=1080)
    a = ap.parse_args()
    if a.mode == "sentences":
        write_sentences(a.vid)
    else:
        if not a.shots:
            fail("shots file required")
        build(a.vid, Path(a.shots), a.mode == "render", Path(a.out) if a.out else None, a.height)


if __name__ == "__main__":
    main()
