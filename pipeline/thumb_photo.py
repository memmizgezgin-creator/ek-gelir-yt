"""Photoreal thumbnails (Studio 2026-12-13: CTR 2.0 percent, 64 percent of views on TV, men 45 to 65+; cartoon
thumbnails read as cheap). Free: Cloudflare Workers AI FLUX makes the picture
(--engine schnell default; klein4b / klein9b = FLUX.2 with an optional Commons reference photo per variant, "ref"), Pillow sets 2 to 3 big words.

    python pipeline/thumb_photo.py <id> [--set] [--engine schnell|klein4b|klein9b] [--compare]

Variants come from config/thumbs-photo.json (id -> {"pick": 1, "variants": [{"text", "prompt", "patent"}...]}) or,
for new videos, from the script front matter (thumb_text/thumb_prompt, _2, _3, and thumb_patent for variant 3).

Template (competitor study 2026-12-14, docs/competitors.md): light, warm and the same on every video, so it stands
out on YouTube's dark UI and on TV. A cream paper panel on the left with 2 to 4 big dark words (the last word in
the accent colour), the picture on the right in a warm sepia grade. A variant with "patent" (thumb_patent) is a real
patent drawing on paper instead of a FLUX picture: public domain, costs no Cloudflare neurons. Writes out/<id>/thumb-variants/photo-N.jpg,
out/<id>/thumbnail.jpg (the picked one) and out/<id>/thumb-compare.jpg. --set uploads thumbnail.jpg to YouTube.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import re
import time

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import cf_budget
from common import ASSETS, OUT, ROOT, fail, find_script, load_json, log, parse_script

TW, TH = 1280, 720
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PAPER = (241, 231, 208)
INK = (34, 24, 15)
ACCENT = (200, 96, 18)
PANEL = 0.46                 # share of the width taken by the paper panel
PATENT_HOSTS = ("patentimages.storage.googleapis.com", "upload.wikimedia.org", "commons.wikimedia.org")
STYLE = ("Photorealistic documentary photograph, 1920s archival industrial photography, Kodak Tri-X 400 film grain, "
         "dramatic workshop lighting, high contrast, dark industrial background, the subject large on the right side of "
         "the frame, dark empty space on the left, no text, no letters, no numbers, no logos, not a cartoon, not an illustration")


ENGINES = {"schnell": "flux-1-schnell", "klein4b": "flux-2-klein-4b", "klein9b": "flux-2-klein-9b"}
UA = {"User-Agent": "ek-gelir-yt thumbnail bot (github.com/memmizgezgin-creator/ek-gelir-yt)"}


def commons_ref(title: str) -> bytes:
    """A Commons file as a reference picture for FLUX.2, at most 512 px on the long side (model input limit)."""
    name = title.removeprefix("File:").replace(" ", "_")
    r = requests.get(f"https://commons.wikimedia.org/wiki/Special:FilePath/{name}", params={"width": 512},
                     headers=UA, timeout=60)
    r.raise_for_status()
    im = Image.open(io.BytesIO(r.content)).convert("RGB")
    im.thumbnail((512, 512))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


class BudgetSpent(Exception):
    """Today's free Cloudflare share is used up (cf_budget)."""


def archive_base(vid: str, n: int) -> Image.Image:
    """Free fallback picture: the n-th largest licensed photo of the episode, filled to 16:9."""
    pics = sorted((p for p in (ASSETS / vid).glob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png")),
                  key=lambda p: -p.stat().st_size)
    if not pics:
        fail(f"{vid}: Cloudflare budget spent and no licensed photos in assets/{vid}")
    return ImageOps.fit(Image.open(pics[(n - 1) % len(pics)]).convert("RGB"), (TW, TH), Image.LANCZOS)


def cf_image(prompt: str, engine: str = "schnell", ref: str | None = None) -> Image.Image:
    """schnell: text only, square 1024. klein4b / klein9b (FLUX.2): native 1280x720 and an optional Commons
    reference photo (input_image_0) so the real object is drawn, not an invented one."""
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    if not token or not account:
        fail("CLOUDFLARE_API_TOKEN / CLOUDFLARE_ACCOUNT_ID missing")
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/@cf/black-forest-labs/{ENGINES[engine]}"
    w, h = (1024, 1024) if engine == "schnell" else (TW, TH)
    if not cf_budget.reserve(ENGINES[engine], kind="thumb", width=w, height=h, ref_mp=0.2 if ref else 0.0):
        raise BudgetSpent(engine)
    text = f"{prompt}. {STYLE}"
    files = None
    if engine != "schnell" and ref:
        text = f"The object in image 1 is the real historical subject; keep its shape and details. {text}"
        files = {"input_image_0": ("ref.png", commons_ref(ref), "image/png")}
    for attempt in range(3):
        if engine == "schnell":
            r = requests.post(url, headers={"Authorization": f"Bearer {token}"},
                              json={"prompt": text[:2000], "steps": 6}, timeout=180)
        else:   # FLUX.2 on Workers AI takes multipart form data
            form = {"prompt": (None, text[:2000]), "width": (None, str(TW)), "height": (None, str(TH))}
            r = requests.post(url, headers={"Authorization": f"Bearer {token}"}, files={**form, **(files or {})},
                              timeout=240)
        if r.ok:
            data = r.json()
            return Image.open(io.BytesIO(base64.b64decode((data.get("result") or data)["image"]))).convert("RGB")
        log(f"cloudflare {engine} {r.status_code}: {r.text[:160]}")
        time.sleep(5 * (attempt + 1))
    fail(f"cloudflare image failed ({engine})")


def frame(img: Image.Image) -> Image.Image:
    """Square 1024 to 16:9: keep the band around the centre, subject stays on the right."""
    w, h = img.size
    ch = int(w * 9 / 16)
    top = int((h - ch) * 0.45)
    return img.crop((0, top, w, top + ch)).resize((TW, TH), Image.LANCZOS)


def paper(w: int, h: int) -> Image.Image:
    """Cream paper with a faint grain, made in code."""
    noise = Image.effect_noise((w, h), 18).filter(ImageFilter.GaussianBlur(0.8))
    base = Image.new("RGB", (w, h), PAPER)
    tint = ImageOps.colorize(noise, (215, 200, 170), (250, 243, 226))
    return Image.blend(base, tint, 0.35)


def sepia(img: Image.Image) -> Image.Image:
    """Warm archive grade: lifts dark FLUX pictures so the thumbnail is not dark on dark."""
    g = ImageOps.autocontrast(img.convert("L"), cutoff=1)
    g = g.point(lambda v: int(40 + v * 0.84))
    warm = ImageOps.colorize(g, (48, 32, 18), (250, 236, 206))
    return Image.blend(warm, img, 0.3)


def lines_for(words: str) -> list[str]:
    """At most two lines, split where the two halves are closest in length."""
    ws = words.replace("|", " ").upper().split()
    if len(ws) < 2:
        return [" ".join(ws)]
    best = min(range(1, len(ws)), key=lambda i: abs(len(" ".join(ws[:i])) - len(" ".join(ws[i:]))))
    return [" ".join(ws[:best]), " ".join(ws[best:])]


def letter(base: Image.Image, words: str) -> Image.Image:
    """Paper panel on the left with the words, accent on the last word, a short rule under them."""
    pw = int(TW * PANEL)
    panel = paper(pw, TH)
    edge = Image.new("L", (pw, TH), 255)
    ImageDraw.Draw(edge).rectangle((pw - 28, 0, pw, TH), fill=0)
    edge = edge.filter(ImageFilter.GaussianBlur(10))
    base.paste(panel, (0, 0), edge)
    d = ImageDraw.Draw(base)
    lines = lines_for(words)
    room = pw - 120
    size = 170
    while size > 40:
        f = ImageFont.truetype(BOLD, size)
        if max(d.textlength(l, font=f) for l in lines) <= room and size * 1.08 * len(lines) <= TH * 0.62:
            break
        size -= 4
    f = ImageFont.truetype(BOLD, size)
    y = (TH - size * 1.08 * len(lines)) / 2 - 10
    for i, l in enumerate(lines):
        x = 54
        ws = l.split()
        for j, w in enumerate(ws):
            last = i == len(lines) - 1 and j == len(ws) - 1
            d.text((x, y), w, font=f, fill=ACCENT if last and len(lines) + len(ws) > 1 else INK)
            x += d.textlength(w + " ", font=f)
        y += size * 1.08
    d.rectangle((56, y + 18, 56 + min(room, 260), y + 28), fill=ACCENT)
    return base


def compose(img: Image.Image, words: str) -> Image.Image:
    base = sepia(frame(img))
    pic = base.crop((int(TW * 0.12), 0, TW, TH)).resize((TW - int(TW * PANEL) + 40, TH), Image.LANCZOS)
    canvas = Image.new("RGB", (TW, TH), PAPER)
    canvas.paste(pic, (int(TW * PANEL) - 40, 0))
    return letter(canvas, words)


def patent_image(src: str) -> Image.Image:
    """A patent drawing from Commons ("File:...") or Google Patents (https URL on an allowed host)."""
    if src.startswith("File:"):
        url = f"https://commons.wikimedia.org/wiki/Special:FilePath/{src.removeprefix('File:').replace(' ', '_')}"
        params = {"width": 1600}
    else:
        host = re.sub(r"^https://([^/]+)/.*$", r"\1", src)
        if not src.startswith("https://") or host not in PATENT_HOSTS:
            raise ValueError(f"thumb_patent must be a Commons 'File:' title or an https URL on {PATENT_HOSTS}")
        url, params = src, None
    r = requests.get(url, params=params, headers=UA, timeout=60)
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("L")


def compose_patent(drawing: Image.Image, words: str) -> Image.Image:
    """The real drawing printed in dark ink on the same paper, right of the panel."""
    canvas = paper(TW, TH)
    g = ImageOps.autocontrast(drawing, cutoff=2)
    box_w, box_h = TW - int(TW * PANEL) - 30, TH - 60
    g.thumbnail((box_w, box_h), Image.LANCZOS)
    g = g.filter(ImageFilter.MinFilter(3))          # patent lines are hairlines; thicken them for a phone screen
    ink = Image.new("RGB", g.size, INK)
    mask = ImageOps.invert(g).point(lambda v: min(255, int(v * 1.3)))
    canvas.paste(ink, (int(TW * PANEL) + (box_w - g.width) // 2 + 10, (TH - g.height) // 2), mask)
    return letter(canvas, words)


def variants_for(vid: str) -> tuple[list[dict], int]:
    cfg = load_json(ROOT / "config" / "thumbs-photo.json", {}).get(vid)
    if cfg:
        return cfg["variants"], int(cfg.get("pick", 1))
    meta = parse_script(find_script(vid)).meta
    out = []
    for suf in ("", "_2", "_3"):
        t, p = meta.get(f"thumb_text{suf}"), meta.get(f"thumb_prompt{suf}")
        if t and p:
            v = {"text": t.replace("|", " "), "prompt": p}
            if suf == "_3" and meta.get("thumb_patent"):
                v["patent"] = meta["thumb_patent"].strip()
            out.append(v)
    if not out:
        fail(f"{vid}: no thumbnail variants in config/thumbs-photo.json or the script")
    return out, 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--set", action="store_true")
    ap.add_argument("--engine", choices=list(ENGINES), default=os.environ.get("THUMB_ENGINE", "schnell"))
    ap.add_argument("--compare", action="store_true",
                    help="engine test: write out/<id>/thumb-engines/<engine>-N.jpg only, leave the live thumbnail alone")
    a = ap.parse_args()
    vars_, pick = variants_for(a.vid)
    d = OUT / a.vid
    vdir = d / ("thumb-engines" if a.compare else "thumb-variants")
    vdir.mkdir(parents=True, exist_ok=True)
    made, engines_used = [], {}
    # Murat 2026-12-17: one of the 3 Test & Compare variants is FLUX.2 klein 4B (more photographic, about 160 neurons),
    # the last variant that is not a patent drawing; without the Commons reference, which did not hold the object.
    mix = os.environ.get("THUMB_MIX_ENGINE", "klein4b")
    plain = [i for i, v in enumerate(vars_[:3], 1) if not v.get("patent")]
    mix_idx = plain[-1] if (mix in ENGINES and mix != a.engine and not a.compare and len(plain) > 1) else None
    for i, v in enumerate(vars_[:3], 1):
        th = None
        eng, ref = (mix, None) if i == mix_idx else (a.engine, v.get("ref"))
        if v.get("patent") and not a.compare:
            try:
                th = compose_patent(patent_image(v["patent"]), v["text"])
                log(f"{a.vid}: variant {i} is the patent drawing {v['patent']}")
            except Exception as e:   # a dead link must not stop the upload; fall back to the FLUX prompt
                log(f"{a.vid}: patent drawing failed ({e}), variant {i} uses its prompt")
        if th is None:
            try:
                try:
                    pic = cf_image(v["prompt"], eng, ref)
                except BudgetSpent:
                    if eng == a.engine:
                        raise
                    log(f"{a.vid}: variant {i} {eng} over budget, uses {a.engine}")
                    eng, ref = a.engine, v.get("ref")
                    pic = cf_image(v["prompt"], eng, ref)
            except BudgetSpent:
                if a.compare:
                    fail(f"{a.vid}: Cloudflare budget spent for today, engine test stopped")
                log(f"{a.vid}: variant {i} uses an archive photo (Cloudflare free share spent today)")
                pic = archive_base(a.vid, i)
            th = compose(pic, v["text"])
        p = vdir / (f"{a.engine}-{i}.jpg" if a.compare else f"photo-{i}.jpg")
        th.save(p, quality=92)
        made.append(th)
        log(f"{a.vid}: {eng} variant {i} '{v['text']}'{' (ref)' if ref and eng != 'schnell' else ''} saved")
        if not a.compare:
            engines_used[str(i)] = eng
    if a.compare:
        return
    (d / "thumb-engines-used.json").write_text(json.dumps(engines_used) + "\n")   # which picture came from which model
    made[min(pick, len(made)) - 1].save(d / "thumbnail.jpg", quality=92)
    sheet = Image.new("RGB", (TW // 2 * len(made), TH // 2))
    for i, th in enumerate(made):
        sheet.paste(th.resize((TW // 2, TH // 2)), (i * TW // 2, 0))
    sheet.save(d / "thumb-compare.jpg", quality=85)
    if a.set:
        import set_thumbnail
        set_thumbnail.main_for(a.vid)


if __name__ == "__main__":
    main()
