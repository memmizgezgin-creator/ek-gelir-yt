"""Photoreal thumbnails (Studio 2026-12-13: CTR 2.0 percent, 64 percent of views on TV, men 45 to 65+; cartoon
thumbnails read as cheap). Free: Cloudflare Workers AI FLUX-1-schnell makes the picture, Pillow sets 2 to 3 big words.

    python pipeline/thumb_photo.py <id> [--set]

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

from common import OUT, ROOT, fail, find_script, load_json, log, parse_script

TW, TH = 1280, 720
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
STYLE = ("Photorealistic documentary photograph, 1920s archival industrial photography, Kodak Tri-X 400 film grain, "
         "dramatic workshop lighting, high contrast, dark industrial background, the subject large on the right side of "
         "the frame, dark empty space on the left, no text, no letters, no numbers, no logos, not a cartoon, not an illustration")


def cf_image(prompt: str) -> Image.Image:
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    if not token or not account:
        fail("CLOUDFLARE_API_TOKEN / CLOUDFLARE_ACCOUNT_ID missing")
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    for attempt in range(3):
        r = requests.post(url, headers={"Authorization": f"Bearer {token}"},
                          json={"prompt": f"{prompt}. {STYLE}"[:2000], "steps": 6}, timeout=180)
        if r.ok:
            data = r.json()
            return Image.open(io.BytesIO(base64.b64decode((data.get("result") or data)["image"]))).convert("RGB")
        log(f"cloudflare {r.status_code}: {r.text[:160]}")
        time.sleep(5 * (attempt + 1))
    fail("cloudflare image failed")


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
    a = ap.parse_args()
    vars_, pick = variants_for(a.vid)
    d = OUT / a.vid
    (d / "thumb-variants").mkdir(parents=True, exist_ok=True)
    made = []
    for i, v in enumerate(vars_[:3], 1):
        th = compose(cf_image(v["prompt"]), v["text"])
        p = d / "thumb-variants" / f"photo-{i}.jpg"
        th.save(p, quality=92)
        made.append(th)
        log(f"{a.vid}: variant {i} '{v['text']}' saved")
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
