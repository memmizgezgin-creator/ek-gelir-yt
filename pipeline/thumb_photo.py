"""Photoreal thumbnails (Studio 2026-12-13: CTR 2.0 percent, 64 percent of views on TV, men 45 to 65+; cartoon
thumbnails read as cheap). Free: Cloudflare Workers AI FLUX makes the picture
(--engine schnell default; klein4b / klein9b = FLUX.2 with an optional Commons reference photo per variant, "ref"), Pillow sets 2 to 3 big words.

    python pipeline/thumb_photo.py <id> [--set] [--engine schnell|klein4b|klein9b] [--compare]

Variants come from config/thumbs-photo.json (id -> {"pick": 1, "variants": [{"text", "prompt"}...]}) or, for new
videos, from the script front matter (thumb_text/thumb_prompt, _2, _3). Writes out/<id>/thumb-variants/photo-N.jpg,
out/<id>/thumbnail.jpg (the picked one) and out/<id>/thumb-compare.jpg. --set uploads thumbnail.jpg to YouTube.
"""
from __future__ import annotations

import argparse
import base64
import io
import os
import time

import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

import cf_budget
from common import ASSETS, OUT, ROOT, fail, find_script, load_json, log, parse_script

TW, TH = 1280, 720
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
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


def compose(img: Image.Image, words: str) -> Image.Image:
    base = frame(img)
    g = Image.new("L", (TW, 1), 0)
    for x in range(TW):
        g.putpixel((x, 0), int(235 * max(0.0, 1 - x / (TW * 0.62))))
    shade = Image.new("RGB", (TW, TH), (8, 6, 4))
    base = Image.composite(shade, base, g.resize((TW, TH)))
    d = ImageDraw.Draw(base)
    ws = words.upper().split()
    def fit(lines):
        size = 190
        while size > 40:
            f = ImageFont.truetype(BOLD, size)
            if max(d.textlength(l, font=f) for l in lines) <= TW * 0.56 and size * 1.1 * len(lines) <= TH * 0.8:
                return size, f
            size -= 6
        return size, ImageFont.truetype(BOLD, size)

    one = [" ".join(ws)]
    size, f = fit(one)
    lines = one
    if len(ws) > 1 and size < 140:          # big words beat a long thin line
        size2, f2 = fit(ws)
        if size2 > size:
            size, f, lines = size2, f2, ws
    y = (TH - size * 1.1 * len(lines)) / 2
    for l in lines:
        d.text((60, y), l, font=f, fill=(255, 210, 31), stroke_width=9, stroke_fill=(0, 0, 0))
        y += size * 1.1
    return base


def variants_for(vid: str) -> tuple[list[dict], int]:
    cfg = load_json(ROOT / "config" / "thumbs-photo.json", {}).get(vid)
    if cfg:
        return cfg["variants"], int(cfg.get("pick", 1))
    meta = parse_script(find_script(vid)).meta
    out = []
    for suf in ("", "_2", "_3"):
        t, p = meta.get(f"thumb_text{suf}"), meta.get(f"thumb_prompt{suf}")
        if t and p:
            out.append({"text": t.replace("|", " "), "prompt": p})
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
    made = []
    for i, v in enumerate(vars_[:3], 1):
        try:
            pic = cf_image(v["prompt"], a.engine, v.get("ref"))
        except BudgetSpent:
            if a.compare:
                fail(f"{a.vid}: Cloudflare budget spent for today, engine test stopped")
            log(f"{a.vid}: variant {i} uses an archive photo (Cloudflare free share spent today)")
            pic = archive_base(a.vid, i)
        th = compose(pic, v["text"])
        p = vdir / (f"{a.engine}-{i}.jpg" if a.compare else f"photo-{i}.jpg")
        th.save(p, quality=92)
        made.append(th)
        log(f"{a.vid}: {a.engine} variant {i} '{v['text']}'{' (ref)' if v.get('ref') and a.engine != 'schnell' else ''} saved")
    if a.compare:
        return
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
