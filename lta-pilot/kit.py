# Scene kit for the LTA animation style: paper, serif heads, inked metal, red leaders, growing ribbon.
# World coordinates are 1920x1080; everything is drawn at 2x and reduced for anti-aliasing.
import json, math, random, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).parent
W, H, F, SS = 1920, 1080, 24, 2
BG = (241, 236, 222); INK = (30, 39, 43); MUT = (93, 105, 107); METAL = (155, 173, 177); DARK = (86, 106, 108)
RED = (173, 62, 38); TEAL = (33, 111, 113); GOLD = (197, 159, 85); TOOL = (211, 194, 158); SHINE = (224, 231, 228)
LEATHER = (138, 96, 60); WHITE = (250, 247, 238); BLUE = (45, 105, 143); PALE = (205, 215, 213)
LIB = '/usr/share/fonts/truetype/liberation/'


@lru_cache(maxsize=256)
def font(kind, size):
    if kind in ('serif', 'serifb'):
        f = ImageFont.truetype(str(HERE / 'fonts/Gelasio.ttf'), size)
        f.set_variation_by_axes([700 if kind == 'serifb' else 400])
        return f
    return ImageFont.truetype(LIB + ('LiberationSans-Bold.ttf' if kind == 'bold' else 'LiberationSans-Regular.ttf'), size)


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def mix(c1, c2, u):
    return tuple(round(lerp(a, b, u)) for a, b in zip(c1, c2))


class Pen:
    """Draws in world coordinates through a camera (zoom about a focus point)."""

    def __init__(self, im, zoom=1.0, focus=(960, 600), at=(960, 600)):
        self.im = im
        self.d = ImageDraw.Draw(im, 'RGBA')
        self.z, self.focus, self.at = zoom, focus, at

    def p(self, xy):
        return ((self.at[0] + (xy[0] - self.focus[0]) * self.z) * SS, (self.at[1] + (xy[1] - self.focus[1]) * self.z) * SS)

    def w(self, v):
        return max(1, round(v * self.z * SS))

    def line(self, pts, fill=INK, width=3, round_=True):
        if len(pts) < 2:
            return
        q = [self.p(p) for p in pts]
        self.d.line(q, fill=fill, width=self.w(width), joint='curve')
        if round_ and width * self.z >= 6:
            r = self.w(width) / 2
            for x, y in (q[0], q[-1]):
                self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def poly(self, pts, fill=None, outline=INK, width=3):
        q = [self.p(p) for p in pts]
        if fill is not None:
            self.d.polygon(q, fill=fill)
        if outline is not None:
            self.d.line(q + [q[0], q[1]], fill=outline, width=self.w(width), joint='curve')

    def rect(self, box, fill=None, outline=INK, width=3, radius=0):
        a, b = self.p(box[:2]), self.p(box[2:])
        if b[0] <= a[0] or b[1] <= a[1]:
            return
        self.d.rounded_rectangle((*a, *b), radius=radius * self.z * SS, fill=fill, outline=outline,
                                 width=self.w(width) if outline is not None else 0)

    def circle(self, c, r, fill=None, outline=INK, width=3):
        a, b = self.p((c[0] - r, c[1] - r)), self.p((c[0] + r, c[1] + r))
        if b[0] - a[0] < 1:
            return
        self.d.ellipse((*a, *b), fill=fill, outline=outline, width=self.w(width) if outline is not None else 0)

    def ellipse(self, box, fill=None, outline=INK, width=3):
        a, b = self.p(box[:2]), self.p(box[2:])
        self.d.ellipse((*a, *b), fill=fill, outline=outline, width=self.w(width) if outline is not None else 0)

    def arc(self, c, r, a0, a1, fill=INK, width=3):
        n = max(8, int(abs(a1 - a0) / 3))
        self.line([(c[0] + r * math.cos(math.radians(lerp(a0, a1, i / n))), c[1] + r * math.sin(math.radians(lerp(a0, a1, i / n))))
                   for i in range(n + 1)], fill, width, round_=False)

    def dashed(self, a, b, fill=INK, width=3, dash=16, gap=10, phase=0.0):
        length = math.dist(a, b)
        if length < 1:
            return
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        s = -(phase % (dash + gap))
        while s < length:
            s0, s1 = max(0, s), min(length, s + dash)
            if s1 > s0:
                self.line([(a[0] + ux * s0, a[1] + uy * s0), (a[0] + ux * s1, a[1] + uy * s1)], fill, width, round_=False)
            s += dash + gap

    def arrow(self, a, b, fill=TEAL, width=6, u=1.0, head=22):
        if u <= 0:
            return
        e = (lerp(a[0], b[0], ease(u)), lerp(a[1], b[1], ease(u)))
        q = math.atan2(b[1] - a[1], b[0] - a[0])
        base = (e[0] - head * .8 * math.cos(q), e[1] - head * .8 * math.sin(q))
        if math.dist(a, e) > head * .8:
            self.line([a, base], fill, width, round_=False)
        self.poly([e, (e[0] - head * math.cos(q - .5), e[1] - head * math.sin(q - .5)),
                   (e[0] - head * math.cos(q + .5), e[1] - head * math.sin(q + .5))], fill=fill, outline=None)

    def text(self, xy, s, kind='bold', size=28, fill=INK, anchor='mm'):
        # text keeps its on-screen size; only its position follows the camera
        self.d.text(self.p(xy), s, font=font(kind, size * SS), fill=fill, anchor=anchor)

    def tag(self, xy, word, u=1.0, fill=INK, size=28, anchor='mm', box=True):
        """A label that pops in on a paper chip."""
        if u <= 0:
            return
        a = int(255 * ease(u * 1.6))
        dy = (1 - ease(u * 1.6)) * 14
        x, y = xy[0] * SS, (xy[1] + dy) * SS
        f = font('bold', size * SS)
        l, t, r, b = self.d.textbbox((x, y), word, font=f, anchor=anchor)
        if box:
            self.d.rounded_rectangle((l - 16 * SS, t - 11 * SS, r + 16 * SS, b + 11 * SS), radius=6 * SS,
                                     fill=WHITE + (int(255 * min(1, ease(u * 1.6) * 5)),), outline=fill + (a,), width=2 * SS)
        self.d.text((x, y), word, font=f, fill=fill + (a,), anchor=anchor)

    def leader(self, label_xy, target, word, u=1.0, fill=INK, size=28):
        if u <= 0:
            return
        k = ease(u * 1.8)
        a, b = (label_xy[0] * SS, label_xy[1] * SS), self.p(target)
        self.d.line([a, (lerp(a[0], b[0], k), lerp(a[1], b[1], k))], fill=fill, width=round(2.5 * SS))
        if k >= 1:
            r = 7 * SS
            self.d.ellipse((b[0] - r, b[1] - r, b[0] + r, b[1] + r), fill=fill)
        self.tag(label_xy, word, u, fill, size)

    def cross(self, c, r, u=1.0, fill=RED, width=10):
        if u > 0:
            self.line([(c[0] - r, c[1] - r), (lerp(c[0] - r, c[0] + r, ease(u * 2)), lerp(c[1] - r, c[1] + r, ease(u * 2)))], fill, width)
        if u > .5:
            self.line([(c[0] + r, c[1] - r), (lerp(c[0] + r, c[0] - r, ease(u * 2 - 1)), lerp(c[1] - r, c[1] + r, ease(u * 2 - 1)))], fill, width)


def part(pts, u):
    """First fraction u of a polyline (by length)."""
    if u >= 1:
        return pts
    if u <= 0:
        return pts[:1]
    total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) * u
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        if d >= total:
            k = total / d if d else 0
            out.append((lerp(a[0], b[0], k), lerp(a[1], b[1], k)))
            break
        out.append(b)
        total -= d
    return out


def normals(pts):
    out = []
    for i in range(len(pts)):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        d = math.dist((ax, ay), (bx, by)) or 1
        out.append(((by - ay) / d, -(bx - ax) / d))
    return out


def ribbon(pen, pts, width=26, u=1.0, face=METAL, shine=SHINE, chunk=5, ends=True):
    """A steel strip. Later stretches cover earlier ones, so loops read as over and under."""
    q = part(pts, u)
    if len(q) < 3:
        return
    nn, h = normals(q), width / 2
    off = lambda i, k: (q[i][0] + nn[i][0] * k * h, q[i][1] + nn[i][1] * k * h)
    edge = max(2.5, min(4.5, width * .14))
    for a in range(0, len(q) - 1, chunk):
        b = min(len(q) - 1, a + chunk)
        idx = range(a, b + 1)
        up, lo = [off(i, 1) for i in idx], [off(i, -1) for i in idx]
        pen.poly(up + lo[::-1], fill=face, outline=None)
        pen.poly([off(i, .55) for i in idx] + [off(i, .08) for i in idx][::-1], fill=shine, outline=None)
        pen.poly([off(i, -.5) for i in idx] + lo[::-1], fill=mix(face, DARK, .55), outline=None)
        pen.line(up, INK, edge)
        pen.line(lo, INK, edge)
    if ends:
        for i in (0, len(q) - 1):
            pen.line([off(i, 1), off(i, -1)], INK, edge)


def coil(path, r, pitch, phase=0.0, squash=1.0, step=5):
    """Helical chip seen from the side: loops marching along a path."""
    out, s = [], 0.0
    for a, b in zip(path, path[1:]):
        d = math.dist(a, b)
        n = max(1, int(d / step))
        tx, ty = ((b[0] - a[0]) / d, (b[1] - a[1]) / d) if d else (1, 0)
        for i in range(n * 4):
            k = i / (n * 4)
            q = (s + d * k) / pitch * math.tau + phase
            x, y = lerp(a[0], b[0], k), lerp(a[1], b[1], k)
            along, across = r * squash * math.cos(q), r * math.sin(q)
            out.append((x + tx * along - ty * across, y + ty * along + tx * across))
        s += d
    return out


def spiral(c, r0, r1, turns, start=-math.pi / 2, n=160, sign=1):
    out = []
    for i in range(n + 1):
        u = i / n
        r = lerp(r0, r1, u)
        a = start + sign * turns * 2 * math.pi * u
        out.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return out


@lru_cache(maxsize=1)
def paper():
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    random.seed(3)
    for _ in range(36000):
        k = random.randrange(-14, 7)
        d.point((random.randrange(W), random.randrange(H)), fill=tuple(max(0, min(255, c + k)) for c in BG))
    return im.resize((W * SS, H * SS), Image.NEAREST)


@lru_cache(maxsize=64)
def load(path):
    return Image.open(path).convert('RGB')


@lru_cache(maxsize=8)
def film_frames(path):
    d = HERE / 'work' / 'frames' / Path(path).stem
    if not d.exists():
        d.mkdir(parents=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', 'fps=24', '-q:v', '2', str(d / '%04d.jpg')], check=True)
    return sorted(d.glob('*.jpg'))


def kenburns(src, size, u, z0=1.0, z1=1.12, focus=(.5, .5), contain=False):
    """Slow push on a still; `size` in world pixels, result at 2x."""
    size = (size[0] * SS, size[1] * SS)
    z = lerp(z0, z1, u)
    r = size[0] / size[1]
    iw, ih = src.size
    cw, ch = (iw, iw / r) if iw / ih < r else (ih * r, ih)
    cw, ch = cw / z, ch / z
    x = max(0, min(iw - cw, focus[0] * iw - cw / 2))
    y = max(0, min(ih - ch, focus[1] * ih - ch / 2))
    return src.resize(size, Image.BICUBIC, box=(x, y, x + cw, y + ch))


def card(pen, box, img, caption, credit, u=1.0, sub=None):
    """Framed archive print with an honest caption. box in world coords (camera ignored)."""
    if u <= 0:
        return
    x0, y0, x1, y1 = box
    dy = (1 - ease(u * 2)) * 40
    layer = pen.im
    d = ImageDraw.Draw(layer)
    s = SS
    y0 += dy; y1 += dy
    d.rectangle(((x0 - 10 + 10) * s, (y0 - 10 + 12) * s, (x1 + 10 + 10) * s, (y1 + 78 + 12) * s), fill=(208, 201, 184))
    d.rectangle(((x0 - 10) * s, (y0 - 10) * s, (x1 + 10) * s, (y1 + 78) * s), fill=WHITE, outline=INK, width=2 * s)
    layer.paste(img, (int(x0 * s), int(y0 * s)))
    size = 24
    while size > 14 and font('bold', size * s).getlength(caption) > (x1 - x0) * s:
        size -= 1
    d.text((x0 * s, (y1 + 16) * s), caption, font=font('bold', size * s), fill=INK, anchor='la')
    size = 19
    while size > 12 and font('sans', size * s).getlength(credit) > (x1 - x0) * s:
        size -= 1
    d.text((x0 * s, (y1 + 48) * s), credit, font=font('sans', size * s), fill=MUT, anchor='la')


class Scene:
    """Timing of one narrated scene: sentence k starts at starts[k]."""

    def __init__(self, info, dur, t):
        self.s, self.dur, self.t = info['starts'] + [dur], dur, t

    def at(self, k, frac=0.0):
        """Time of sentence k, or a fraction of the way through it."""
        return lerp(self.s[k], self.s[k + 1], frac)

    def u(self, k, frac=0.0, over=.8):
        """0..1 progress of something that appears at at(k, frac) and takes `over` seconds."""
        return max(0.0, min(1.0, (self.t - self.at(k, frac)) / over))

    def on(self, a, b=None):
        a = self.at(*a)
        b = self.dur + 1 if b is None else self.at(*b)
        return a <= self.t < b


def render(video, section, heads, draw, out):
    """draw(i, scene, pen, canvas) paints scene i. Renders frames in parallel and muxes the narration."""
    work = HERE / 'work' / video
    timing = json.loads((work / 'timing.json').read_text())
    D = [math.ceil((x['dur'] + x.get('tail', .35)) * F) / F for x in timing]
    total = sum(D)
    index = [(i, n) for i, d in enumerate(D) for n in range(round(d * F))]

    def frame(k):
        i, n = index[k]
        t = n / F
        im = paper().copy()
        sc = Scene(timing[i], D[i], t)
        draw(i, sc, im)
        d = ImageDraw.Draw(im, 'RGBA')
        s = SS
        # fixed header and footer above the scene layer
        d.rectangle((0, 0, W * s, 232 * s), fill=BG)
        d.rectangle((0, 1000 * s, W * s, H * s), fill=BG)
        d.text((60 * s, 34 * s), 'LOST TOOL ARCHIVE  /  ' + section, font=font('sans', 21 * s), fill=TEAL, anchor='la')
        d.text((1860 * s, 34 * s), f'{i + 1:02d} / {len(D):02d}', font=font('sans', 21 * s), fill=MUT, anchor='ra')
        d.line((60 * s, 70 * s, 1860 * s, 70 * s), fill=MUT, width=2 * s)
        d.text((60 * s, 92 * s), heads[i][0], font=font('serifb', 58 * s), fill=INK, anchor='la')
        d.text((60 * s, 176 * s), heads[i][1], font=font('serif', 31 * s), fill=INK, anchor='la')
        d.line((60 * s, 1018 * s, 1860 * s, 1018 * s), fill=MUT, width=1 * s)
        d.text((60 * s, 1032 * s), 'DRAWINGS ARE SCHEMATIC, NOT TO SCALE', font=font('sans', 19 * s), fill=MUT, anchor='la')
        d.rectangle((0, 1072 * s, W * s * (sum(D[:i]) + t) / total, H * s), fill=TEAL)
        return im.reduce(SS)

    render.frame = frame
    if '--stills' in sys.argv:
        step = float(sys.argv[sys.argv.index('--stills') + 1])
        only = int(sys.argv[sys.argv.index('--scene') + 1]) if '--scene' in sys.argv else None
        ks = [k for k in range(0, len(index), int(step * F)) if only is None or index[k][0] == only]
        ims = [frame(k).resize((480, 270), Image.BILINEAR) for k in ks]
        rows = (len(ims) + 3) // 4
        sheet = Image.new('RGB', (1920 + 12, rows * 273), (20, 20, 20))
        for j, (k, im) in enumerate(zip(ks, ims)):
            sheet.paste(im, ((j % 4) * 483, (j // 4) * 273))
            ImageDraw.Draw(sheet).text(((j % 4) * 483 + 440, (j // 4) * 273 + 250), f'{k / F:.0f}s', fill=(160, 0, 0))
        name = work / f'stills{"" if only is None else only}.jpg'
        sheet.save(name, quality=85)
        print(name, len(ims), 'frames; total', round(total, 1), 's', D)
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    silent, audio = work / 'silent.mp4', work / 'narration.wav'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(F),
                          '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', str(silent)],
                         stdin=subprocess.PIPE)
    global _FRAME
    _FRAME = frame
    with Pool(4) as pool:
        for k, raw in enumerate(pool.imap(_raw, range(len(index)), chunksize=4)):
            p.stdin.write(raw)
            if k % 240 == 0:
                print('frame', k, '/', len(index), flush=True)
    p.stdin.close()
    assert p.wait() == 0
    with wave.open(str(audio), 'wb') as w:
        w.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
        for i, d in enumerate(D):
            w.writeframes(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(work / f'voice{i}.wav'), '-af', 'apad',
                                                   '-t', str(d), '-ar', '24000', '-ac', '1', '-f', 's16le', '-']))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(silent), '-i', str(audio), '-map', '0:v:0', '-map', '1:a:0',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', str(out)], check=True)
    print('FINAL', round(total, 2), out, flush=True)


_FRAME = None


def _FRAME_CALL(q):
    return _FRAME(q)


def _raw(k):
    return _FRAME(k).tobytes()
