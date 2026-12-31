"""Framed archive stills: warm one-tone picture in a white frame over its own blurred dark copy, source on screen.

    python lta3d/archive.py plan.json ASSETS OUT     # writes OUT/f%05d.jpg (24 fps, frame number = time on the film)

plan.json: [{"start": s, "end": s, "img": "howe-11", "caption": "US PATENT 4,750"}, ...]
"""
import glob, json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1920, 1080, 24
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Anton-Regular.ttf')


def tone(im):
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
    return ImageOps.colorize(g, black=(22, 17, 13), white=(244, 235, 216), mid=(133, 115, 95))


def layers(path, caption):
    src = ImageOps.exif_transpose(Image.open(path)).convert('RGBA')
    flat = Image.new('RGBA', src.size, 'white'); flat.alpha_composite(src)
    im = tone(flat.convert('RGB'))
    bg = ImageOps.fit(im, (W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
    bg = Image.blend(bg, Image.new('RGB', (W, H), (8, 6, 5)), .62)
    card = ImageOps.expand(ImageOps.contain(im, (1440, 820), Image.LANCZOS), border=16, fill=(250, 246, 236))
    label = None
    if caption:
        f = ImageFont.truetype(FONT, 34)
        x0, y0, x1, y1 = f.getbbox(caption)
        label = Image.new('RGBA', (x1 - x0 + 36, y1 - y0 + 28), (12, 10, 8, 225))
        ImageDraw.Draw(label).text((18 - x0, 14 - y0), caption, font=f, fill=(244, 235, 216, 255))
    return bg, card, label


def shot(path, caption, n):
    """n frames with a slow push in and the card drifting a little."""
    bg, card, label = layers(path, caption)
    for i in range(n):
        u = i / max(n - 1, 1)
        s = 1.0 + .055 * u
        fr = bg.copy()
        # affine instead of resize: sub-pixel motion, no jitter
        cw, ch = card.size
        ox, oy = (W - cw * s) / 2, (H - ch * s) / 2 - 24 + 8 * (1 - u)
        data = (1 / s, 0, -ox / s, 0, 1 / s, -oy / s)
        moved = card.convert('RGBA').transform((W, H), Image.AFFINE, data, resample=Image.BICUBIC)
        shade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        shade.paste((0, 0, 0, 150), (int(ox) + 14, int(oy) + 22, int(ox + cw * s) + 14, int(oy + ch * s) + 22))
        fr.paste(shade.filter(ImageFilter.BoxBlur(16)), (0, 0), shade.filter(ImageFilter.BoxBlur(16)))
        fr.paste(moved, (0, 0), moved)
        if label: fr.paste(label, (64, H - label.height - 48), label)
        yield fr


def main(plan, assets, out):
    os.makedirs(out, exist_ok=True)
    for p in json.load(open(plan)):
        if 'img' not in p: continue                      # 3D scene, rendered elsewhere
        a, b = int(round(p['start'] * FPS)), int(round(p['end'] * FPS))
        hits = glob.glob(os.path.join(assets, p.get('pool', ''), p['img'] + '.*'))
        if not hits: sys.exit(f"no picture {p.get('pool', '')}/{p['img']} in {assets}")
        path = hits[0]
        for i, fr in enumerate(shot(path, p.get('caption'), b - a)):
            fr.save(os.path.join(out, f'f{a + i:05d}.jpg'), quality=93)
        print(p['img'], a, b, flush=True)


def sheet(plan, assets, out):
    """One middle frame per still, to check crops and captions."""
    stills = [p for p in json.load(open(plan)) if 'img' in p]
    page = Image.new('RGB', (6 * 320, ((len(stills) + 5) // 6) * 180), 'black')
    for n, p in enumerate(stills):
        hits = glob.glob(os.path.join(assets, p.get('pool', ''), p['img'] + '.*'))
        if not hits: print('MISSING', p.get('pool'), p['img']); continue
        fr = list(shot(hits[0], p.get('caption'), 3))[1].resize((320, 180), Image.LANCZOS)
        ImageDraw.Draw(fr).text((4, 2), f"{n} {p['img']}", fill=(255, 210, 0))
        page.paste(fr, ((n % 6) * 320, (n // 6) * 180))
    page.save(out, quality=88)


if __name__ == '__main__':
    if sys.argv[1] == '--sheet': sheet(*sys.argv[2:5])
    else: main(*sys.argv[1:4])
