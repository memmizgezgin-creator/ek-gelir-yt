"""Thumbnail 1280x720: bold illustrated scene + 2 to 4 huge words.

The click decides everything, so the thumbnail is the one place we spend credit:
1. DeepInfra FLUX-1-dev (prepaid credit, DEEPINFRA_API_KEY), about 1 cent an image
2. fal.ai FLUX dev (remaining prepaid credit, FAL_KEY) if DeepInfra fails
3. Free fallback: Pillow over a licensed Commons image
The model draws the picture only. Text is set by Pillow so it is always sharp
and spelled right. Front matter: thumb_prompt (scene), thumb_text (2-4 words).
Writes out/<id>/thumbnail.jpg and out/<id>/thumb-variants/*.jpg, logs cost to
out/<id>/costs.json.
"""
from __future__ import annotations

import argparse
import base64
import io
import os
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

from common import ASSETS, OUT, fail, find_script, load_json, log, parse_script, save_json

TW, TH = 1280, 720
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
STYLE = ("Bold clean cartoon illustration, thick black outlines, flat warm saturated colors, "
         "exaggerated facial expression with huge eyes and open mouth, storybook editorial style, "
         "strong contrast, dramatic warm lighting, simple dark uncluttered background, square "
         "composition with the character and the object both large and centered. "
         "Absolutely no text, letters, numbers or logos.")
VARIANTS = int(os.environ.get('THUMB_AI_VARIANTS', '3'))   # produce.yml uses 2 AI + 1 archive photo (style B)
COST_PER_IMAGE = {"deepinfra": 0.009, "fal": 0.025}   # USD, approximate list prices


def gen_deepinfra(prompt: str, seed: int) -> Image.Image | None:
    key = os.environ.get("DEEPINFRA_API_KEY")
    if not key:
        return None
    r = requests.post("https://api.deepinfra.com/v1/inference/black-forest-labs/FLUX-1-dev",
                      headers={"Authorization": f"Bearer {key}"},
                      json={"prompt": prompt, "width": 1024, "height": 1024, "num_inference_steps": 28,
                            "seed": seed}, timeout=180)
    if not r.ok:
        log(f"deepinfra {r.status_code}: {r.text[:200]}")
        return None
    img = (r.json().get("images") or [None])[0]
    if not img:
        return None
    return Image.open(io.BytesIO(base64.b64decode(img.split(",", 1)[-1]))).convert("RGB")


def gen_fal(prompt: str, seed: int) -> Image.Image | None:
    key = os.environ.get("FAL_KEY")
    if not key:
        return None
    r = requests.post("https://fal.run/fal-ai/flux/dev", headers={"Authorization": f"Key {key}"},
                      json={"prompt": prompt, "image_size": "square_hd", "seed": seed,
                            "num_images": 1}, timeout=180)
    if not r.ok:
        log(f"fal {r.status_code}: {r.text[:200]}")
        return None
    url = r.json()["images"][0]["url"]
    return Image.open(io.BytesIO(requests.get(url, timeout=60).content)).convert("RGB")


def archive_base(vid: str, script) -> Image.Image:
    credits = load_json(OUT / vid / "credits.json", [])
    key = script.meta.get("thumb_key", "")
    pick = next((c for c in credits if c["key"] == key), credits[0] if credits else None)
    canvas = Image.new("RGB", (TW, TH), (24, 21, 18))
    if pick:
        img = ImageOps.exif_transpose(Image.open(ASSETS / vid / pick["file"])).convert("RGB")
        img = ImageEnhance.Contrast(img).enhance(1.15)
        obj = ImageOps.contain(img, (int(TW * 0.55), int(TH * 0.92)), Image.LANCZOS)
        glow = Image.new("RGB", (TW, TH), (24, 21, 18))
        glow.paste(obj, (TW - obj.width - 30, (TH - obj.height) // 2))
        canvas = Image.blend(canvas, glow.filter(ImageFilter.GaussianBlur(30)), 0.5)
        canvas.paste(obj, (TW - obj.width - 30, (TH - obj.height) // 2))
    return canvas


def overlay_text(base: Image.Image, words: str) -> Image.Image:
    """Scene on the right, solid title panel on the left: text never covers the picture."""
    img = Image.new("RGB", (TW, TH), (16, 12, 10))
    if base.width / base.height > 1.4:      # archive fallback is already a 16:9 layout
        img = ImageOps.fit(base, (TW, TH), Image.LANCZOS)
        scene_x = int(TW * 0.4)
    else:
        scene = ImageOps.fit(base, (TH, TH), Image.LANCZOS)
        scene_x = TW - TH
        img.paste(scene, (scene_x, 0))
        # soft blend of the scene's left edge into the panel
        fade = Image.new("L", (TW, TH), 0)
        df = ImageDraw.Draw(fade)
        for x in range(160):
            df.line([(scene_x + x, 0), (scene_x + x, TH)], fill=int(255 * (1 - x / 160)))
        img = Image.composite(Image.new("RGB", (TW, TH), (16, 12, 10)), img, fade)
    d = ImageDraw.Draw(img)
    lines = words.upper().split("|") if "|" in words else _split(words.upper())
    colors = [(255, 255, 255), (255, 200, 40), (255, 255, 255), (255, 200, 40)]
    max_w = scene_x + 60 - 70
    size = 170
    while size > 50 and (max(d.textlength(l, font=ImageFont.truetype(BOLD, size)) for l in lines) > max_w
                         or len(lines) * size * 1.08 > TH * 0.86):
        size -= 6
    f = ImageFont.truetype(BOLD, size)
    total = len(lines) * int(size * 1.08)
    y = (TH - total) // 2
    for i, ln in enumerate(lines):
        d.text((44, y), ln, font=f, fill=colors[i % 4], stroke_width=max(6, size // 14), stroke_fill=(0, 0, 0))
        y += int(size * 1.08)
    return img


def _split(text: str) -> list[str]:
    w = text.split()
    if len(w) <= 2:
        return w
    half = (len(w) + 1) // 2
    return [" ".join(w[:half]), " ".join(w[half:])]


def ab_set(script, out: Path, words: str, costs: dict) -> None:
    """Three different ideas for YouTube Studio Test & Compare, in out/<id>/test-compare/.
    1 is the current thumbnail, 2 and 3 come from thumb_prompt_2/thumb_text_2 and _3."""
    ab = out / "test-compare"
    ab.mkdir(parents=True, exist_ok=True)
    Image.open(out / "thumbnail.jpg").save(ab / "1.jpg", quality=90)
    for n in (2, 3):
        scene = script.meta.get(f"thumb_prompt_{n}")
        if not scene:
            log(f"thumbnail A/B: no thumb_prompt_{n}, skipped")
            continue
        prompt = f"{scene} {STYLE}"
        img, src = gen_deepinfra(prompt, 2000 + n), "deepinfra"
        if img is None:
            img, src = gen_fal(prompt, 2000 + n), "fal"
        if img is None:
            continue
        costs["items"].append({"what": f"test-compare thumbnail {n}", "service": src,
                               "usd_estimate": COST_PER_IMAGE[src]})
        overlay_text(img, script.meta.get(f"thumb_text_{n}") or words).save(ab / f"{n}.jpg", quality=90)
        log(f"thumbnail A/B {n} from {src}")
    costs["total_usd_estimate"] = round(sum(c["usd_estimate"] for c in costs["items"]), 3)
    save_json(out / "costs.json", costs)


def sepia_photo(path: Path, focus: tuple = (0.5, 0.45)) -> Image.Image:
    """Archive photo, full bleed, sepia toned and darkened on the left where the words go."""
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    # the object sits right of centre, clear of the words: crop so the focus point lands at about 70 % across
    fx, fy = focus
    scale = max(TW / img.width, TH / img.height) * 1.15
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    x = int(min(max(fx * img.width - TW * 0.70, 0), img.width - TW))
    y = int(min(max(fy * img.height - TH * 0.5, 0), img.height - TH))
    img = img.crop((x, y, x + TW, y + TH))
    g = ImageOps.autocontrast(ImageOps.grayscale(img), cutoff=1)
    img = ImageOps.colorize(g, black=(18, 12, 8), white=(240, 222, 188), mid=(140, 108, 74))
    img = ImageEnhance.Contrast(img).enhance(1.12)
    shade = Image.new("L", (TW, TH), 0)
    ds = ImageDraw.Draw(shade)
    for x in range(TW):                       # dark on the left 45 %, fading out to 70 %
        a = 235 if x < TW * 0.45 else max(0, int(235 * (1 - (x - TW * 0.45) / (TW * 0.25))))
        ds.line([(x, 0), (x, TH)], fill=a)
    img = Image.composite(Image.new("RGB", (TW, TH), (12, 9, 7)), img, shade)
    vig = Image.new("L", (TW, TH), 0)
    ImageDraw.Draw(vig).ellipse([-TW * 0.25, -TH * 0.35, TW * 1.25, TH * 1.35], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    return Image.composite(img, Image.new("RGB", (TW, TH), (8, 6, 5)), vig)


def text_on_photo(img: Image.Image, words: str) -> Image.Image:
    d = ImageDraw.Draw(img)
    lines = words.upper().split("|") if "|" in words else _split(words.upper())
    colors = [(255, 255, 255), (255, 200, 40), (255, 255, 255), (255, 200, 40)]
    max_w, size = int(TW * 0.52), 170
    while size > 50 and (max(d.textlength(l, font=ImageFont.truetype(BOLD, size)) for l in lines) > max_w
                         or len(lines) * size * 1.08 > TH * 0.86):
        size -= 6
    f = ImageFont.truetype(BOLD, size)
    y = (TH - len(lines) * int(size * 1.08)) // 2
    for i, ln in enumerate(lines):
        d.text((44, y), ln, font=f, fill=colors[i % 4], stroke_width=max(6, size // 14), stroke_fill=(0, 0, 0))
        y += int(size * 1.08)
    return img


def contact_sheets(vid: str, out: Path) -> None:
    """Numbered tiles of every archive photo, so Claude can pick thumbnail photos by looking (prompts/thumb-b.md)."""
    credits = load_json(OUT / vid / "credits.json", [])
    files = [c for c in credits if (ASSETS / vid / c["file"]).exists()]
    dst = out / "thumb-candidates"
    dst.mkdir(parents=True, exist_ok=True)
    for old in dst.glob("sheet-*.jpg"):
        old.unlink()
    tw, th, cols, per = 400, 300, 6, 24
    f = ImageFont.truetype(BOLD, 34)
    index = {}
    for s in range(0, len(files), per):
        chunk = files[s:s + per]
        sheet = Image.new("RGB", (cols * tw, ((len(chunk) + cols - 1) // cols) * th), (30, 30, 30))
        d = ImageDraw.Draw(sheet)
        for k, c in enumerate(chunk):
            n = s + k + 1
            index[str(n)] = c["file"]
            img = ImageOps.contain(ImageOps.exif_transpose(Image.open(ASSETS / vid / c["file"])).convert("RGB"),
                                   (tw - 8, th - 8))
            x, y = (k % cols) * tw, (k // cols) * th
            sheet.paste(img, (x + (tw - img.width) // 2, y + (th - img.height) // 2))
            d.rectangle([x + 4, y + 4, x + 84, y + 48], fill=(0, 0, 0))
            d.text((x + 10, y + 8), str(n), font=f, fill=(255, 210, 60))
        sheet.save(dst / f"sheet-{s // per + 1:02d}.jpg", quality=85)
    save_json(dst / "index.json", index)
    log(f"{vid}: {len(files)} candidate photos on {len(list(dst.glob('sheet-*.jpg')))} sheets")


def style_b(vid: str, script, out: Path) -> None:
    """Free archive style: three real Commons photos (sepia, one object close), same big words as the current set.
    Writes out/<id>/style-b/1-3.jpg and compare.jpg (current thumbnails on top, style B below)."""
    credits = load_json(OUT / vid / "credits.json", [])
    files = [(c, ASSETS / vid / c["file"]) for c in credits if (ASSETS / vid / c["file"]).exists()]
    if not files:
        fail(f"{vid}: no archive photos in assets/{vid} (run images.py first)")
    def score(item):
        c, f = item
        try:
            w, h = Image.open(f).size
        except Exception:
            return 0
        return w * h * (3 if c["key"] == script.meta.get("thumb_key") else 1)
    picks, keys = [], set()
    for c, f in sorted(files, key=score, reverse=True):       # biggest pictures, different subjects
        if c["key"] in keys:
            continue
        picks.append(f)
        keys.add(c["key"])
        if len(picks) == 3:
            break
    texts = [script.meta.get("thumb_text"), script.meta.get("thumb_text_2"), script.meta.get("thumb_text_3")]
    focus = [(0.5, 0.45)] * 3
    chosen = load_json(out / "thumb-b.json", [])          # Claude's picks (prompts/thumb-b.md), best first
    index = load_json(out / "thumb-candidates" / "index.json", {})
    if chosen:
        picks, focus = [], []
        for c in chosen[:3]:
            f = ASSETS / vid / index.get(str(c.get("photo")), "")
            if f.is_file():
                picks.append(f)
                focus.append(tuple(c.get("focus", (0.5, 0.45))))
                if c.get("text"):
                    texts[len(picks) - 1] = c["text"]
        log(f"style B: {len(picks)} photos picked by Claude")
    dst = out / "style-b"
    dst.mkdir(parents=True, exist_ok=True)
    made = []
    for n, f in enumerate(picks, 1):
        words = texts[n - 1] or texts[0] or ""
        p = dst / f"{n}.jpg"
        text_on_photo(sepia_photo(f, focus[n - 1]), words).save(p, quality=90)
        made.append(p)
        log(f"style B {n}: {f.name} '{words}'")
    if made and os.environ.get("THUMB_B_AS_VARIANT"):
        var_dir = out / "thumb-variants"
        var_dir.mkdir(parents=True, exist_ok=True)
        n = len(list(var_dir.glob("v*.jpg"))) + 1
        Image.open(made[0]).save(var_dir / f"v{n}.jpg", quality=90)
        log(f"style B photo saved as thumbnail variant v{n}")
    current = sorted((out / "test-compare").glob("[123].jpg")) or [out / "thumbnail.jpg"]
    tw, th = 640, 360
    sheet = Image.new("RGB", (tw * 3 + 40, th * 2 + 150), (245, 243, 238))
    d = ImageDraw.Draw(sheet)
    fl = ImageFont.truetype(BOLD, 30)
    d.text((10, 8), f"{vid}  A: current (cartoon)", font=fl, fill=(20, 20, 20))
    d.text((10, th + 80), f"{vid}  B: archive photo", font=fl, fill=(20, 20, 20))
    for i, p in enumerate(current[:3]):
        sheet.paste(Image.open(p).resize((tw, th)), (10 + i * (tw + 10), 50))
    for i, p in enumerate(made):
        sheet.paste(Image.open(p).resize((tw, th)), (10 + i * (tw + 10), th + 122))
    sheet.save(dst / "compare.jpg", quality=88)


SERIF_IT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SEPIA_STYLE = ("Photorealistic archival photograph from the early 1900s, monochrome, film grain, soft window "
               "light, shallow depth of field, the worker seen from the side or behind, face turned away or out "
               "of frame, nobody looking at the camera, the machine and the hands large in the left two thirds "
               "of the frame, darker empty wall in the top right. Absolutely no text, letters, numbers or logos.")


def sepia_tone(img: Image.Image) -> Image.Image:
    g = ImageEnhance.Contrast(ImageOps.grayscale(img)).enhance(1.12)
    return ImageOps.colorize(g, black=(28, 20, 12), white=(238, 222, 190), mid=(150, 118, 80))


def sepia_title(img: Image.Image, word: str, small: str = "History of") -> Image.Image:
    """Genre template (docs/competitors.md): small italic serif line over one big bold condensed serif word,
    top right, cream on a soft dark vignette, no color accents."""
    img = img.copy()
    shade = Image.new("L", (TW, TH), 0)
    ds = ImageDraw.Draw(shade)
    for i in range(260):
        ds.rectangle([TW - 760 + i, 0, TW, 300 - i // 2], fill=int(150 * i / 260))
    shade = shade.filter(ImageFilter.GaussianBlur(60))
    img = Image.composite(Image.new("RGB", (TW, TH), (14, 10, 6)), img, shade)
    cream, margin, top = (244, 232, 206), 56, 46
    d = ImageDraw.Draw(img)
    fs = ImageFont.truetype(SERIF_IT, 54)
    # big word: render wide, then squeeze horizontally to a condensed look
    lines = word.upper().split("|")
    size = 170
    while True:
        fb = ImageFont.truetype(SERIF_BOLD, size)
        widths = [d.textlength(l, font=fb) * 0.74 for l in lines]
        if max(widths) <= 640 or size <= 70:
            break
        size -= 6
    y = top + 62
    d.text((TW - margin - d.textlength(small, font=fs), top), small, font=fs, fill=cream)
    for l in lines:
        w = int(d.textlength(l, font=fb)) + 20
        layer = Image.new("RGBA", (w, int(size * 1.25)), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((10, 0), l, font=fb, fill=cream + (255,), stroke_width=2, stroke_fill=(20, 14, 8, 255))
        layer = layer.resize((int(layer.width * 0.74), layer.height), Image.LANCZOS)
        img.paste(layer, (TW - margin - layer.width, y), layer)
        y += int(size * 0.98)
    return img


def sepia_variant(vid: str, script, out: Path, costs: dict) -> None:
    """One genre-template thumbnail for Test & Compare: out/<id>/test-compare/sepia.jpg.
    Front matter: thumb_sepia_prompt (scene), thumb_sepia_word (1-2 words, | for a second line)."""
    scene = script.meta.get("thumb_sepia_prompt") or script.meta.get("thumb_prompt", "")
    word = script.meta.get("thumb_sepia_word") or script.meta["title"].split(":")[-1].split("|")[0].strip()
    key = os.environ.get("DEEPINFRA_API_KEY")
    img = None
    if key:
        r = requests.post("https://api.deepinfra.com/v1/inference/black-forest-labs/FLUX-1-dev",
                          headers={"Authorization": f"Bearer {key}"},
                          json={"prompt": f"{scene} {SEPIA_STYLE}", "width": 1344, "height": 768,
                                "num_inference_steps": 28, "seed": 3101}, timeout=180)
        if r.ok and (r.json().get("images") or [None])[0]:
            b = r.json()["images"][0]
            img = Image.open(io.BytesIO(base64.b64decode(b.split(",", 1)[-1]))).convert("RGB")
            costs["items"].append({"what": "sepia template thumbnail", "service": "deepinfra",
                                   "usd_estimate": COST_PER_IMAGE["deepinfra"]})
        else:
            log(f"sepia: deepinfra {r.status_code} {r.text[:200]}")
    if img is None:
        img = archive_base(vid, script)
    img = sepia_tone(ImageOps.fit(img, (TW, TH), Image.LANCZOS))
    dst = out / "test-compare"
    dst.mkdir(parents=True, exist_ok=True)
    sepia_title(img, word).save(dst / "sepia.jpg", quality=92)
    costs["total_usd_estimate"] = round(sum(c["usd_estimate"] for c in costs["items"]), 3)
    save_json(out / "costs.json", costs)
    log(f"sepia template thumbnail: {dst / 'sepia.jpg'}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    args = ap.parse_args()
    script = parse_script(find_script(args.vid))
    out = OUT / args.vid
    var_dir = out / "thumb-variants"
    var_dir.mkdir(parents=True, exist_ok=True)
    words = script.meta.get("thumb_text") or script.meta.get("slug", "").replace("-", " ")
    scene = script.meta.get("thumb_prompt", "")
    costs = load_json(out / "costs.json", {"items": []})
    if os.environ.get("THUMB_STYLE") == "contact":
        contact_sheets(args.vid, out)
        return
    if os.environ.get("THUMB_STYLE") == "sepia":
        sepia_variant(args.vid, script, out, costs)
        return
    if os.environ.get("THUMB_STYLE") == "b":
        style_b(args.vid, script, out)
        return
    if os.environ.get("THUMB_AB"):
        ab_set(script, out, words, costs)
        return
    made: list[Path] = sorted(var_dir.glob("v*.jpg"))
    if made and not os.environ.get("THUMB_REGEN"):
        log(f"thumbnail: reusing {len(made)} existing variants (set THUMB_REGEN=1 to make new ones)")
        scene = ""
    else:
        made = []
    if scene:
        for i in range(VARIANTS):
            # Test & Compare: variant 2 and 3 may carry their own idea (thumb_prompt_2, thumb_text_2, ...)
            sfx = "" if i == 0 else f"_{i + 1}"
            v_scene = script.meta.get(f"thumb_prompt{sfx}") or scene
            v_words = script.meta.get(f"thumb_text{sfx}") or words
            prompt = f"{v_scene} {STYLE}"
            img, src = gen_deepinfra(prompt, 1000 + i), "deepinfra"
            if img is None:
                img, src = gen_fal(prompt, 1000 + i), "fal"
            if img is None:
                break
            costs["items"].append({"what": f"thumbnail variant {i + 1}", "service": src,
                                   "usd_estimate": COST_PER_IMAGE[src]})
            p = var_dir / f"v{i + 1}.jpg"
            overlay_text(img, v_words).save(p, quality=90)
            made.append(p)
            log(f"thumbnail variant {i + 1} from {src}")
    if not made:
        p = var_dir / "archive.jpg"
        overlay_text(archive_base(args.vid, script), words).save(p, quality=90)
        made.append(p)
        log("thumbnail: free archive fallback (no image credit key or generation failed)")
    choice = int(script.meta.get("thumb_pick", "1")) - 1
    Image.open(made[min(choice, len(made) - 1)]).save(out / "thumbnail.jpg", quality=90)
    costs["total_usd_estimate"] = round(sum(c["usd_estimate"] for c in costs["items"]), 3)
    save_json(out / "costs.json", costs)


if __name__ == "__main__":
    main()
