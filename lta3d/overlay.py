"""Draw the labels over the rendered frames: python overlay.py DIR  (writes DIR/o/fNNNNN.jpg)"""
import sys, os, json, glob
from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1]; os.makedirs(os.path.join(d, 'o'), exist_ok=True)
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Anton-Regular.ttf')
for p in sorted(glob.glob(os.path.join(d, 'f*.jpg'))):
    im = Image.open(p).convert('RGBA'); W, H = im.size
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for l in json.load(open(p[:-4] + '.json')):
        a = int(255 * l['alpha']); col = (255, 122, 38) if l['red'] else (255, 244, 222)
        if l['big']:
            f = ImageFont.truetype(F, int(H * .17))
            g.text((l['at'][0] * W, l['at'][1] * H), l['text'], font=f, anchor='ma', fill=(*col, a), stroke_width=int(H * .009), stroke_fill=(20, 12, 6, a)); continue
        f = ImageFont.truetype(F, int(H * .044)); x, y = l['at'][0] * W, l['at'][1] * H
        if l['anchor'] is None and l['at'][0] == .5: x -= g.textlength(l['text'], font=f) / 2
        x0, y0, x1, y1 = g.textbbox((x, y), l['text'], font=f); m = H * .014
        box = (x0 - m * 1.4, y0 - m, x1 + m * 1.4, y1 + m)
        if l['anchor']:
            ax, ay = l['anchor'][0] * W, l['anchor'][1] * H
            sx = min(box[2], max(box[0], ax)); sy = box[1] if ay < box[1] else box[3] if ay > box[3] else (box[1] + box[3]) / 2
            g.line((sx, sy, ax, ay), fill=(*col, a), width=max(2, int(H * .004)))
            r = H * .008; g.ellipse((ax - r, ay - r, ax + r, ay + r), fill=(*col, a))
        g.rounded_rectangle(box, radius=m * .6, fill=(18, 13, 9, int(a * .82)), outline=(*col, a), width=max(2, int(H * .003)))
        g.text((x, y), l['text'], font=f, fill=(*col, a))
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(d, 'o', os.path.basename(p)), quality=94)
