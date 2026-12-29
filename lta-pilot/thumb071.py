# 071 covers on the channel template (pipeline/thumb_photo.py), with real pictures instead of generated ones:
# the generated carriage had its pipe lying across the rails. 1 and 2 are public domain, 3 is a frame of the film.
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageFilter
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'pipeline'))
import thumb_photo as t
A = R / 'lta-pilot/archive/c071'; O = R / 'out/071'; V = O / 'thumb-variants'; V.mkdir(parents=True, exist_ok=True)
X = int(t.TW * t.PANEL) - 40; W = t.TW - X
def cover(src, box, words):
    im = Image.open(A / src).convert('RGB').crop(box)
    c = Image.new('RGB', (t.TW, t.TH), t.PAPER)
    c.paste(t.sepia(im.resize((W, t.TH), Image.LANCZOS)), (X, 0))
    return t.letter(c, words)
def fitbox(x, y, w):            # box with the picture field's shape
    return (x, y, x + w, y + round(w * t.TH / W))
m = [cover('carriage2.jpg', fitbox(330, 0, 932), 'PUSHED BY AIR'), cover('pipe2.jpg', fitbox(120, 40, 935), 'JUST THIS PIPE')]
f = '/tmp/f071.png'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', sys.argv[1] if len(sys.argv) > 1 else '8.6', '-i', str(R / 'lta-pilot/out/071-full.mp4'), '-frames:v', '1', f], check=True)
# mirrored so the carriage stands right of the words
im = Image.open(f).convert('RGB').crop((0, 262, 1290, 988)).transpose(Image.FLIP_LEFT_RIGHT)
m.append(t.compose_scene(im.resize((t.TW, t.TH), Image.LANCZOS), 'JUST AIR'))
for i, im in enumerate(m, 1): im.save(V / f'photo-{i}.jpg', quality=92)
m[0].save(O / 'thumbnail.jpg', quality=92)
s = Image.new('RGB', (t.TW // 2 * 3, t.TH // 2))
for i, im in enumerate(m): s.paste(im.resize((t.TW // 2, t.TH // 2)), (i * t.TW // 2, 0))
s.save(O / 'thumb-compare.jpg', quality=85)
