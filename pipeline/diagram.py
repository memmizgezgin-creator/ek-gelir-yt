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

Motion (Murat 2026-12-22: the competitor's drawings move). Optional "motion" on a part:
  {"spin": 90}                  turns 90 degrees per second around "about": [x, y] (default the part's centre);
                                positive is clockwise on screen
  {"move": [dx, dy], "over": 3} travels dx, dy percent in 3 s from the moment the part appears, then stays;
                                add "loop": true to repeat (a feeding tool, a particle, a falling chip)
  {"flow": 1}                   dashes run along a line, arrow, arc or poly (chip flow, coolant, force, current);
                                negative runs the other way
  {"vibrate": 0.4}              shakes by 0.4 percent (heat, atoms, flutter)
Keys can be combined. Extra shape "glow" {"c": [x, y], "r": r, "grow": 3}: red-orange heat that builds up over
"grow" seconds and flickers.

CLI preview (no narration needed):  python pipeline/diagram.py <spec.json> <out_dir>
"""
from __future__ import annotations

import json
import math
import subprocess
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
    elif shape == "glow":
        cx, cy = cv.pt(p["c"])
        r = int(p["r"] / 100 * W * SS * p.get("_k", 1.0))
        if r > 2:
            g = Image.radial_gradient("L").resize((2 * r, 2 * r))        # 0 at the centre, growing outwards
            rim = max(1, g.getpixel((r, 0)))                            # its value on the circle, below 255
            layer = Image.new("RGBA", g.size, (0, 0, 0, 0))
            for colour, reach, strength in (((190, 40, 10), 1.0, 190), ((255, 135, 30), 0.65, 225), ((255, 232, 165), 0.3, 235)):
                alpha = g.point(lambda v: int(max(0.0, 1 - v / (rim * reach)) * strength * p.get("_k", 1.0)))
                spot = Image.new("RGBA", g.size, colour + (0,))
                spot.putalpha(alpha)
                layer.alpha_composite(spot)
            cv.img.alpha_composite(layer, (int(cx) - r, int(cy) - r))
    else:
        raise ValueError(f"unknown diagram shape {shape}")


MOTION_KEYS = {"spin", "about", "move", "over", "loop", "flow", "vibrate"}


def moving(p: dict) -> bool:
    return bool(p.get("motion")) or p.get("shape") == "glow"


def outline(p: dict) -> list[tuple[float, float]]:
    """The part's path in frame pixels (for flow dashes, spinning and centres)."""
    def px(q):
        return (q[0] / 100 * W, q[1] / 100 * H)
    shape = p["shape"]
    if shape == "rect":
        x0, y0, x1, y1 = p["box"]
        pts = [px(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        return _rot(pts, px(((x0 + x1) / 2, (y0 + y1) / 2)), p.get("rot", 0))
    if shape == "poly":
        return [px(q) for q in p["pts"]]
    if shape in ("line", "arrow"):
        return [px(p["from"]), px(p["to"])]
    if shape == "arc":
        cx, cy = px(p["c"])
        r, a0, a1 = p["r"] / 100 * W, p["a0"], p["a1"]
        n = max(12, int(abs(a1 - a0) / 3))
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
                for k in range(n + 1)]
    return [px(p["c"] if "c" in p else p["at"])]


def posed(p: dict, t: float, born: float) -> dict:
    """The part as it looks t seconds into the shot; born is when it appeared."""
    m = p.get("motion") or {}
    unknown = set(m) - MOTION_KEYS
    if unknown:
        raise ValueError(f"unknown motion key {sorted(unknown)} on part {p.get('id')}")
    age = max(0.0, t - born)
    q = dict(p)
    if p["shape"] == "glow":
        k = min(1.0, age / max(0.1, float(p.get("grow", 2))))
        q["_k"] = max(0.05, k) * (1 + 0.05 * math.sin(t * 13) + 0.03 * math.sin(t * 29))
    dx = dy = 0.0
    if "move" in m:
        f = age / max(0.1, float(m.get("over", 2)))
        f = f % 1.0 if m.get("loop") else min(1.0, f)
        dx, dy = m["move"][0] * f, m["move"][1] * f
    if "vibrate" in m:
        amp, phase = float(m["vibrate"]), sum(map(ord, str(p.get("id", ""))))
        dx += amp * math.sin(t * 31 + phase)
        dy += amp * math.cos(t * 27 + phase * 1.7)
    turn = float(m.get("spin", 0)) * age

    def pos(pt):
        x, y = pt[0] / 100 * W, pt[1] / 100 * H
        if turn:
            about = m.get("about")
            if about:
                centre = (about[0] / 100 * W, about[1] / 100 * H)
            else:
                pts = outline(p)
                centre = (sum(a for a, _ in pts) / len(pts), sum(b for _, b in pts) / len(pts))
                if p["shape"] in ("circle", "arc"):
                    centre = (p["c"][0] / 100 * W, p["c"][1] / 100 * H)
            x, y = _rot([(x, y)], centre, turn)[0]
        return [x / W * 100 + dx, y / H * 100 + dy]

    if not (turn or dx or dy):
        return q
    if p["shape"] == "rect":
        q.update(shape="poly", pts=[pos((x / W * 100, y / H * 100)) for x, y in outline(p)])
    elif p["shape"] == "poly":
        q["pts"] = [pos(a) for a in p["pts"]]
    elif p["shape"] in ("line", "arrow"):
        q["from"], q["to"] = pos(p["from"]), pos(p["to"])
    elif p["shape"] == "arc":
        about = m.get("about") or p["c"]
        q["c"] = pos(p["c"]) if list(about) != list(p["c"]) else [p["c"][0] + dx, p["c"][1] + dy]
        q["a0"], q["a1"] = p["a0"] + turn, p["a1"] + turn
    else:
        key = "c" if "c" in p else "at"
        q[key] = pos(p[key])
    return q


def draw_flow(cv: Canvas, p: dict, t: float) -> None:
    speed = float((p.get("motion") or {}).get("flow", 0))
    if not speed:
        return
    pts = outline(p)
    if p["shape"] in ("rect", "poly"):
        pts = pts + [pts[0]]
    if len(pts) < 2:
        raise ValueError(f"flow needs a line, arrow, arc or poly (part {p.get('id')})")
    dash, gap = 22.0, 30.0
    at = (t * 130 * speed) % (dash + gap) - (dash + gap)
    colour = (255, 238, 214) if int(p.get("w", 5)) >= 9 else ACCENT
    width = max(4, int(p.get("w", 5)) - 1) * SS
    run_len = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = math.dist(a, b)
        if seg <= 0:
            continue
        first = math.floor((run_len - at - dash) / (dash + gap)) + 1
        start = at + first * (dash + gap)
        while start < run_len + seg:
            s0, s1 = max(0.0, start - run_len), min(seg, start + dash - run_len)
            if s1 > s0:
                line = [((a[0] + (b[0] - a[0]) * u / seg) * SS, (a[1] + (b[1] - a[1]) * u / seg) * SS) for u in (s0, s1)]
                cv.d.line(line, fill=colour, width=width)
            start += dash + gap
        run_len += seg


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


def states(spec: dict) -> list[dict]:
    """What is on screen in every step: parts (in drawing order), accent, labels, quote."""
    parts = {p["id"]: p for p in spec.get("parts", [])}
    shown: list[str] = []
    labels: list[tuple[dict, bool]] = []
    out = []
    for k, st in enumerate(spec["steps"]):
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
        labels = labels[-6:] + [(lb, False) for lb in st.get("labels", [])]
        out.append({"parts": [parts[i] for i in shown], "accent": set(st.get("accent", [])),
                    "labels": list(labels), "quote": st.get("quote"), "step": k})
    return out


def born_times(sts: list[dict], starts: list[float]) -> dict[str, float]:
    born: dict[str, float] = {}
    for st in sts:
        for p in st["parts"]:
            born.setdefault(p["id"], starts[st["step"]])
    return born


class Step:
    """One build step. Still things are drawn once; moving parts are redrawn per frame between them and the labels."""

    def __init__(self, spec: dict, st: dict, born: dict[str, float]) -> None:
        self.born, self.accent = born, st["accent"]
        self.movers = [p for p in st["parts"] if moving(p)]
        cv = Canvas()
        if spec.get("title"):
            cv.tracked((50, 8.5), spec["title"].upper(), 50, INK, 8)
        if spec.get("sub"):
            cv.tracked((50, 14.0), spec["sub"].upper(), 24, GREY, 5)
        for p in st["parts"]:
            if not moving(p):
                draw_part(cv, p, p["id"] in self.accent)
        self.base = paper_bg().convert("RGBA")
        self.base.alpha_composite(cv.img.resize((W, H), Image.LANCZOS))
        top = Canvas()
        for lb, _ in st["labels"]:
            draw_label(top, lb, bool(set(lb.get("for", [])) & self.accent))
        if st["quote"]:
            draw_quote(top, st["quote"])
        self.top = top.img.resize((W, H), Image.LANCZOS)

    def frame(self, t: float) -> Image.Image:
        img = self.base.copy()
        if self.movers:
            cv = Canvas()
            for p in self.movers:
                q = posed(p, t, self.born.get(p["id"], 0.0))
                draw_part(cv, q, p["id"] in self.accent)
                draw_flow(cv, q, t)
            box = cv.img.getbbox()
            if box:
                box = (box[0] // SS * SS, box[1] // SS * SS, min(W * SS, box[2] + SS), min(H * SS, box[3] + SS))
                part = cv.img.crop(box)
                img.alpha_composite(part.reduce(SS), (box[0] // SS, box[1] // SS))
        img.alpha_composite(self.top)
        return img.convert("RGB")


def frames(spec: dict) -> list[Image.Image]:
    """One still per step (review sheets and validation), moving parts shown a little into their motion."""
    sts = states(spec)
    born = born_times(sts, [4.0 * k for k in range(len(sts))])
    return [Step(spec, st, born).frame(4.0 * st["step"] + 2.5) for st in sts]


def render_clip(spec: dict, k: int, starts: list[float], offset: float, seconds: float, dst: Path, fps: int = 25) -> bool:
    """Moving clip of step k, starting `offset` seconds into the shot. False if nothing moves in this step."""
    sts = states(spec)
    step = Step(spec, sts[k], born_times(sts, starts))
    if not step.movers:
        return False
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                             "-pix_fmt", "yuv420p", str(dst)], stdin=subprocess.PIPE)
    for i in range(max(2, int(round(seconds * fps)))):
        proc.stdin.write(step.frame(offset + i / fps).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError(f"ffmpeg failed for diagram clip {dst}")
    return True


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
