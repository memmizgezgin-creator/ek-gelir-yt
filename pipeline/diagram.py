"""Step-by-step mechanism diagram shots (explainer format, 2026-12-18).

Teardown of Inked Engineering "You Can't Clamp a Ball" (680K in one day): the scenes that held viewers were
single plain drawings on cream paper, built up one part at a time, a capitalised label appearing on the sentence
that names the part, only the part being explained in the accent colour, primary-source quotes on screen.

A "diagram" shot in <script>.shots.json:

  {"s": 6, "type": "diagram",
   "title": "WIND MEETS A FLAT DECK", "sub": "CROSS-SECTION, SEEN FROM THE END",      (sub optional)
   "parts": [ {"id": "deck", "shape": "rect", "box": [30, 52, 70, 55]},
              {"id": "wind", "shape": "arrow", "from": [8, 50], "to": [28, 50]} ],
   "steps": [ {"s": 6, "show": ["deck"], "labels": [{"text": "THE ROAD DECK", "at": [50, 62], "to": [50, 55]}]},
              {"s": 7, "show": ["wind"], "accent": ["wind"], "labels": [{"text": "WIND", "at": [18, 44]}]},
              {"s": 11, "clear": true, "quote": {"text": "the twist feeds itself", "by": "R. H. GRANT, 1914"}} ]}

Coordinates are percent of the 1920x1080 frame (x of the width, y of the height; radii are percent of the width).
Keep the drawing inside y 14 to 82 (the burned-in captions use the bottom strip).
Shapes: rect {"box": [x0, y0, x1, y1], "rot": degrees}, circle {"c": [x, y], "r": r}, line / arrow {"from", "to"},
poly {"pts": [[x, y], ...]}, arc {"c", "r", "a0", "a1", "arrow": true} (degrees, 0 = right, 90 = down), text {"at", "text"}.
Optional on any shape: "fill": "paper" (default for closed shapes) | "metal" | "none", "w": stroke width.
A step shows its "show" parts and "labels" on top of everything shown before; "clear": true drops earlier labels,
"hide" removes parts drawn earlier, "accent" lists the part ids drawn in the accent colour in that step only. A step starts on sentence "s"; the first
step starts with the shot. Every step needs at least MIN_STEP seconds (shots.py checks it).

CLI preview (no narration needed):  python pipeline/diagram.py <spec.json> <out_dir>
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
SS = 2                       # draw at 2x and downsample so lines are smooth
MIN_STEP = 1.2               # seconds a step must stay on screen
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
PAPER = (238, 231, 217)
INK = (46, 42, 38)
GREY = (120, 112, 104)
ACCENT = (196, 98, 28)
FILLS = {"paper": (226, 222, 212), "metal": (196, 196, 192)}


def paper_bg() -> Image.Image:
    """Cream paper: flat colour, soft blotches, a few specks, light edge shading. Deterministic."""
    import random
    rnd = random.Random(7)
    base = Image.new("RGB", (W, H), PAPER)
    blot = Image.new("L", (W // 8, H // 8), 128)
    px = blot.load()
    for y in range(blot.height):
        for x in range(blot.width):
            px[x, y] = 128 + rnd.randint(-14, 14)
    blot = blot.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
    shade = Image.merge("RGB", (blot, blot, blot))
    base = Image.blend(base, Image.composite(base, Image.new("RGB", (W, H), (214, 205, 188)), blot), 0.55)
    d = ImageDraw.Draw(base)
    for _ in range(70):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.choice((1, 1, 2))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(206, 196, 178))
    edge = Image.new("L", (W, H), 0)
    ImageDraw.Draw(edge).rectangle([60, 50, W - 60, H - 50], fill=255)
    edge = edge.filter(ImageFilter.GaussianBlur(120))
    base = Image.composite(base, Image.new("RGB", (W, H), (205, 194, 174)), edge)
    del shade
    return base


class Canvas:
    def __init__(self) -> None:
        self.img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def pt(self, p) -> tuple[float, float]:
        return (p[0] / 100 * W * SS, p[1] / 100 * H * SS)

    def tracked(self, center, text: str, size: int, fill, track: int = 6, font: str = BOLD, anchor: str = "c") -> tuple[float, float, float, float]:
        f = ImageFont.truetype(font, size * SS)
        widths = [self.d.textlength(ch, font=f) for ch in text]
        total = sum(widths) + track * SS * (len(text) - 1)
        cx, cy = self.pt(center)
        x = cx - total / 2 if anchor == "c" else cx if anchor == "l" else cx - total
        y = cy - size * SS * 0.5
        x0 = x
        for ch, w in zip(text, widths):
            self.d.text((x, y), ch, font=f, fill=fill)
            x += w + track * SS
        return (x0, y, x0 + total, y + size * SS)

    def arrowhead(self, a, b, color, size: float = 30) -> None:
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        s = size * SS
        pts = [b, (b[0] - s * math.cos(ang - 0.42), b[1] - s * math.sin(ang - 0.42)),
               (b[0] - s * math.cos(ang + 0.42), b[1] - s * math.sin(ang + 0.42))]
        self.d.polygon(pts, fill=color)


def _rot(points, center, deg):
    a = math.radians(deg)
    cx, cy = center
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in points]


def draw_part(cv: Canvas, p: dict, accent: bool) -> None:
    ink = ACCENT if accent else INK
    w = int(p.get("w", 5)) * SS
    shape = p["shape"]
    fillname = p.get("fill", "paper")
    fill = None if fillname == "none" else FILLS.get(fillname, FILLS["paper"])
    if shape in ("rect", "poly"):
        if shape == "rect":
            x0, y0, x1, y1 = p["box"]
            pts = [cv.pt(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            if p.get("rot"):
                pts = _rot(pts, cv.pt(((x0 + x1) / 2, (y0 + y1) / 2)), p["rot"])
        else:
            pts = [cv.pt(q) for q in p["pts"]]
        cv.d.polygon(pts, fill=fill, outline=None)
        cv.d.line(pts + [pts[0]], fill=ink, width=w, joint="curve")
    elif shape == "circle":
        cx, cy = cv.pt(p["c"])
        r = p["r"] / 100 * W * SS
        cv.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=ink, width=w)
    elif shape in ("line", "arrow"):
        a, b = cv.pt(p["from"]), cv.pt(p["to"])
        if shape == "arrow":
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            b2 = (b[0] - 24 * SS * math.cos(ang), b[1] - 24 * SS * math.sin(ang))
            cv.d.line([a, b2], fill=ink, width=w)
            cv.arrowhead(a, b, ink, 34)
        else:
            cv.d.line([a, b], fill=ink, width=w)
    elif shape == "arc":
        cx, cy = cv.pt(p["c"])
        r = p["r"] / 100 * W * SS
        a0, a1 = p["a0"], p["a1"]
        n = max(12, int(abs(a1 - a0) / 3))
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
        cv.d.line(pts, fill=ink, width=w, joint="curve")
        if p.get("arrow"):
            cv.arrowhead(pts[-4], pts[-1], ink, 34)
    elif shape == "text":
        cv.tracked(p["at"], p["text"].upper(), int(p.get("size", 30)), ink, 4)
    else:
        raise ValueError(f"unknown diagram shape {shape}")


def draw_label(cv: Canvas, lb: dict, accent: bool) -> None:
    color = ACCENT if (accent or lb.get("accent")) else INK
    lines = lb["text"].upper().split("|")
    size = int(lb.get("size", 34))
    for k, line in enumerate(lines):
        center = (lb["at"][0], lb["at"][1] + k * size * 1.35 / H * 100)
        box = cv.tracked(center, line.strip(), size, color, 5, anchor=lb.get("anchor", "c"))
    if lb.get("to"):
        t = cv.pt(lb["to"])
        bx = cv.pt(lb["at"])
        sx = min(max(t[0], box[0]), box[2])
        sy = box[3] + 8 * SS if t[1] > bx[1] else box[1] - 8 * SS
        cv.d.line([(sx, sy), t], fill=GREY, width=2 * SS)
        cv.d.ellipse([t[0] - 6 * SS, t[1] - 6 * SS, t[0] + 6 * SS, t[1] + 6 * SS], fill=color)


def draw_quote(cv: Canvas, q: dict) -> None:
    f = ImageFont.truetype(SERIF, 58 * SS)
    words, lines, cur = f'\u201c{q["text"]}\u201d'.split(), [], ""
    maxw = W * SS * 0.72
    for wd in words:
        trial = (cur + " " + wd).strip()
        if cv.d.textlength(trial, font=f) > maxw and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
    lines.append(cur)
    cx, cy = cv.pt(q.get("at", [50, 44]))
    y = cy - len(lines) * 36 * SS
    for ln in lines:
        tw = cv.d.textlength(ln, font=f)
        cv.d.text((cx - tw / 2, y), ln, font=f, fill=ACCENT if q.get("accent", True) else INK)
        y += 76 * SS
    if q.get("by"):
        cv.tracked((q.get("at", [50, 44])[0], y / (H * SS) * 100 + 3), q["by"].upper(), 24, GREY, 4)


def frames(spec: dict) -> list[Image.Image]:
    """One frame per step, each building on the previous one."""
    parts = {p["id"]: p for p in spec.get("parts", [])}
    bg = paper_bg()
    shown: list[str] = []
    labels: list[tuple[dict, bool]] = []
    out = []
    for st in spec["steps"]:
        for pid in st.get("show", []):
            if pid not in parts:
                raise ValueError(f"diagram step shows unknown part {pid}")
            if pid not in shown:
                shown.append(pid)
        for pid in st.get("hide", []):
            if pid in shown:
                shown.remove(pid)
        if st.get("clear"):
            labels = []
        acc = set(st.get("accent", []))
        cv = Canvas()
        if spec.get("title"):
            cv.tracked((50, 8.5), spec["title"].upper(), 50, INK, 8)
        if spec.get("sub"):
            cv.tracked((50, 14.0), spec["sub"].upper(), 24, GREY, 5)
        for pid in shown:
            draw_part(cv, parts[pid], pid in acc)
        labels = labels[-6:] + [(lb, False) for lb in st.get("labels", [])]
        for lb, _ in labels:
            draw_label(cv, lb, bool(set(lb.get("for", [])) & acc))
        if st.get("quote"):
            draw_quote(cv, st["quote"])
        layer = cv.img.resize((W, H), Image.LANCZOS)
        frame = bg.copy().convert("RGBA")
        frame.alpha_composite(layer)
        out.append(frame.convert("RGB"))
    return out


def step_starts(s: dict, sents: list[dict], a: float, b: float) -> list[float]:
    """Start time of every step: the first with the shot, the others on their sentence."""
    starts = [a]
    for k, st in enumerate(s["steps"][1:], 2):
        si = int(st["s"])
        if si >= len(sents):
            raise ValueError(f"diagram step {k}: sentence {si} does not exist")
        starts.append(max(a, sents[si]["start"]))
    for k in range(1, len(starts)):
        if starts[k] - starts[k - 1] < MIN_STEP:
            raise ValueError(f"diagram step {k + 1} starts {starts[k] - starts[k - 1]:.1f}s after step {k} (minimum {MIN_STEP}s): merge them or pick a later sentence")
    if b - starts[-1] < MIN_STEP:
        raise ValueError(f"last diagram step has only {b - starts[-1]:.1f}s before the next shot")
    return starts


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1]))
    dst = Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for i, fr in enumerate(frames(spec), 1):
        fr.save(dst / f"step-{i:02d}.jpg", quality=92)
    print(f"{len(spec['steps'])} frames in {dst}")
