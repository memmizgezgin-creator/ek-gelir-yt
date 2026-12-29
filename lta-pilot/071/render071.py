# 071 pilot renderer: mechanism scenes (piston, leather seal, leak) with openly licensed archive photos inset or full frame.
import json, math, os, subprocess, wave
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, F = 1920, 1080, 24
BG = (241, 236, 222); INK = (30, 39, 43); MUT = (93, 105, 107); METAL = (155, 173, 177)
DARK = (86, 106, 108); RED = (173, 62, 38); TEAL = (33, 111, 113)
LEATHER = (138, 96, 60); CAR = (211, 194, 158); SHINE = (224, 231, 228)
TX0, TX1, TY0, TY1 = 120, 1800, 430, 520
LIB = '/usr/share/fonts/truetype/liberation/'

def serif(size, bold=False):
    f = ImageFont.truetype('fonts/Gelasio.ttf', size)
    try:
        f.set_variation_by_axes([700 if bold else 400])
    except Exception:
        pass
    return f

def sans(size, bold=False):
    name = 'LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf'
    for base in (LIB, LIB.replace('liberation', 'liberation2')):
        if os.path.exists(base + name):
            return ImageFont.truetype(base + name, size)
    return ImageFont.load_default()

HEAD = serif(50, True); SUB = serif(28); LABEL = sans(24, True); SMALL = sans(19); CRED = sans(17)

SCENES = [
    ('The railway that ran on air', 'A piston, a pipe and a slot along the top.', 'mech'),
    ('Archive: the pipe on the line', 'Period photograph of the atmospheric pipe, credit below.', 'photo'),
    ('Pressure pushes the car', 'The piston moves; the car rides on top of it.', 'mech_inset'),
    ('Archive: the pumping engine', 'Period image of the pumping works, credit below.', 'photo'),
    ('Everything depends on one seal', 'A flap of greased leather over the slot.', 'seal_inset'),
    ('A leak ends the journey', 'When pressure falls, the car stops.', 'leak'),
]
CREDITS = json.load(open('assets/credits.json')) if Path('assets/credits.json').exists() else []
PHOTOS = [f"assets/{c['file']}" for c in CREDITS]

def credit_line(idx, width=110):
    if idx is None or idx >= len(CREDITS):
        return 'ARCHIVE IMAGE'
    c = CREDITS[idx]
    return ('ARCHIVE  •  ' + c['artist'] + '  •  ' + c['license'])[:width]

@lru_cache(maxsize=16)
def fit(src, size):
    return ImageOps.fit(Image.open(src).convert('RGB'), size, Image.LANCZOS)

def ken(src, size, t, dur):
    img = fit(src, size)
    k = 0.93 + 0.07 * min(1.0, t / dur)
    cw, ch = int(size[0] * k), int(size[1] * k)
    x, y = (size[0] - cw) // 2, (size[1] - ch) // 2
    return img.crop((x, y, x + cw, y + ch)).resize(size, Image.BILINEAR)

def txt(d, xy, s, f=LABEL, fill=INK, anchor='lt'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def arrow(d, a, b, c=TEAL, w=4):
    d.line([a, b], fill=c, width=w)
    q = math.atan2(b[1] - a[1], b[0] - a[0]); l = 15
    d.polygon([b, (b[0] - l * math.cos(q - .5), b[1] - l * math.sin(q - .5)),
               (b[0] - l * math.cos(q + .5), b[1] - l * math.sin(q + .5))], fill=c)

def leader(d, xy, target, word, c=INK):
    txt(d, xy, word, LABEL, c)
    d.line([(xy[0] + 5, xy[1] + 28), target], fill=c, width=2)
    d.ellipse((target[0] - 4, target[1] - 4, target[0] + 4, target[1] + 4), fill=c)

def header(d, heading, sub):
    txt(d, (60, 40), 'LOST TOOL ARCHIVE  /  ATMOSPHERIC RAILWAY', SMALL, TEAL)
    d.line((60, 72, W - 60, 72), fill=MUT, width=2)
    txt(d, (60, 92), heading, HEAD, INK)
    txt(d, (60, 166), sub, SUB, INK)

def tube(d):
    d.rounded_rectangle((TX0, TY0, TX1, TY1), radius=18, fill=METAL, outline=INK, width=4)
    d.rectangle((TX0 + 30, TY0 - 6, TX1 - 30, TY0 + 6), fill=DARK)

def flap(d, lift=0.0):
    y0 = TY0 - 10 - lift
    d.polygon([(TX0 + 30, y0), (TX1 - 30, y0), (TX1 - 30, y0 + 12), (TX0 + 30, y0 + 12)], fill=LEATHER, outline=INK)

def piston(d, x):
    d.rounded_rectangle((x - 18, TY0 + 12, x + 18, TY1 - 12), radius=8, fill=INK)
    d.line((x, TY0 + 12, x, 390), fill=INK, width=8)
    d.rounded_rectangle((x - 95, 300, x + 95, 390), radius=14, fill=CAR, outline=INK, width=4)
    txt(d, (x, 345), 'CAR', LABEL, INK, 'mm')

def pressure(d, x):
    if x - 40 > TX0 + 60:
        arrow(d, (max(TX0 + 20, x - 200), 475), (x - 40, 475), RED, 6)
        txt(d, (max(TX0 + 20, x - 200), 545), 'AIR PRESSURE', LABEL, RED)

def footer(d, i, photo_mode, t, dur):
    d.line((60, 1000, W - 60, 1000), fill=MUT, width=1)
    txt(d, (60, 1012), 'SOURCE PHOTO' if photo_mode else 'SCHEMATIC • NOT TO SCALE', SMALL, MUT)
    txt(d, (W - 60, 1012), f'{i + 1:02d} / {len(SCENES):02d}', SMALL, MUT, 'rt')
    d.rectangle((0, 1076, int(W * min(1, t / dur)), H), fill=TEAL)

def photo_for(k):
    return PHOTOS[k] if k is not None and k < len(PHOTOS) else None

def frame(i, t, dur):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    title, sub, mode = SCENES[i]
    u = min(1.0, t / dur)
    header(d, title, sub)
    if mode == 'photo':
        k = 0 if i == 1 else 2
        src = photo_for(k) or photo_for(0)
        if src:
            im.paste(ken(src, (1800, 680), t, dur), (60, 240))
        txt(d, (60, 940), credit_line(k if photo_for(k) else 0), CRED, MUT)
        footer(d, i, True, t, dur)
        return im
    tube(d)
    if mode == 'mech':
        x = 260 + 150 * u
        pressure(d, x); piston(d, x); flap(d)
        leader(d, (1320, 600), (x, 500), 'PISTON', INK)
    elif mode == 'mech_inset':
        x = 260 + 500 * u
        pressure(d, x); flap(d); piston(d, x)
        leader(d, (x + 30, 600), (x, 500), 'PISTON', INK)
        src = photo_for(1)
        if src:
            im.paste(ken(src, (560, 320), t, dur), (1240, 600))
            txt(d, (1240, 930), credit_line(1, 70), CRED, MUT)
    elif mode == 'seal_inset':
        x = 200 + 1400 * u
        lift = 22 * math.exp(-((x - 900) / 120) ** 2)
        flap(d, lift); piston(d, x); pressure(d, x)
        leader(d, (1000, 250), (900, 418), 'LEATHER FLAP', RED)
        src = photo_for(3) or photo_for(1)
        if src:
            im.paste(ken(src, (560, 320), t, dur), (1240, 600))
            txt(d, (1240, 930), credit_line(3 if photo_for(3) else 1, 70), CRED, MUT)
    elif mode == 'leak':
        x = 700
        flap(d); piston(d, x)
        d.line((1080, 420, 1100, 432, 1120, 422), fill=RED, width=3)
        d.ellipse((1092, 424, 1108, 436), fill=RED)
        for j in range(5):
            y = 420 - ((t * 110 + j * 28) % 120)
            d.ellipse((1100 + (j - 2) * 9 - 5, y - 5, 1100 + (j - 2) * 9 + 5, y + 5), fill=TEAL)
        txt(d, (1000, 560), 'PRESSURE FALLS', LABEL, RED)
        txt(d, (1000, 596), 'CAR STOPS', LABEL, INK)
    footer(d, i, False, t, dur)
    return im

def durations():
    n = len(Path('script.txt').read_text().splitlines())
    out = []
    for i in range(n):
        s = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                           '-of', 'csv=p=0', f'voice{i}.aiff']))
        out.append(math.ceil((s + .4) * F) / F)
    return out

if __name__ == '__main__':
    D = durations()
    assert len(D) == len(SCENES), f'{len(D)} lines vs {len(SCENES)} scenes'
    Path('out').mkdir(exist_ok=True)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(F), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                          '-pix_fmt', 'yuv420p', 'out/silent.mp4'], stdin=subprocess.PIPE)
    for i, dur in enumerate(D):
        for n in range(round(dur * F)):
            p.stdin.write(frame(i, n / F, dur).tobytes())
        print('scene', i, round(dur, 2), flush=True)
    p.stdin.close(); assert p.wait() == 0
    with wave.open('out/narration.wav', 'wb') as out:
        out.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
        for i, dur in enumerate(D):
            out.writeframes(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'voice{i}.aiff', '-af', 'apad',
                                                     '-t', str(dur), '-ar', '24000', '-ac', '1', '-f', 's16le', '-']))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'out/silent.mp4', '-i', 'out/narration.wav',
                    '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                    '-movflags', '+faststart', 'out/sample.mp4'], check=True)
    print('FINAL', round(sum(D), 3), flush=True)
