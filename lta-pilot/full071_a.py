# Full-length 071, part A: shared helpers and sections 0 to 3. Mechanism drawings come from the pilot (r071.py).
import json, math
from PIL import Image, ImageOps
from kit import *
import r071
from r071 import (ARCH, GROUND, SKY, BRICK, WOOD, HILL, HILL2, SEA, EARTH, scenery, carriage, track, pipe_side, locomotive, engine_house,
                  cross_section, valve_side, gauge, wheel)

PICKS = json.loads((ARCH / 'picks071full.json').read_text())
SHOTS = {}
AIR = TEAL
FILM = [1.0]   # how much faster the drawing clock runs than real time (full071.py); film clips are slowed back by it


def H(k):
    """Fixed pseudo-random number 0..1, so that dots do not line up in stripes."""
    return math.sin(k * 127.1) * 43758.5 % 1


def shot(i, k, frac=0.0, kind='draw', key=None):
    """Registers a shot of section i that starts at sentence k (or a fraction of the way through it)."""
    def deco(fn):
        SHOTS.setdefault(i, []).append((k + frac, k, frac, kind, key, fn))
        return fn
    return deco


class B:
    """Clock of one shot: t seconds since it began, d its length, u its progress; at(k) progress since a sentence."""

    def __init__(self, sc, t0, t1):
        self.sc, self.t, self.d, self.T = sc, sc.t - t0, t1 - t0, sc.t
        self.u = min(1, self.t / max(.1, self.d))

    def p(self, sec, over=.6):
        return max(0.0, min(1.0, (self.t - sec) / over))

    def at(self, k, frac=0.0, over=.6):
        return self.sc.u(k, frac, over)

    def z(self, a, b):
        return lerp(a, b, ease(self.u))


class RPen(Pen):
    """Pen that also turns the world (degrees, uphill to the right) about a point."""

    def __init__(self, im, deg, about, zoom=1.0, focus=(960, 600), at=(960, 600)):
        super().__init__(im, zoom, focus, at)
        self.c, self.q = about, -math.radians(deg)

    def p(self, xy):
        dx, dy = xy[0] - self.c[0], xy[1] - self.c[1]
        return super().p((self.c[0] + dx * math.cos(self.q) - dy * math.sin(self.q), self.c[1] + dx * math.sin(self.q) + dy * math.cos(self.q)))

    def rect(self, box, fill=None, outline=INK, width=3, radius=0):
        x0, y0, x1, y1 = box
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, outline, width)

    def circle(self, c, r, fill=None, outline=INK, width=3):
        x, y = self.p(c)
        r = r * self.z * SS
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=self.w(width) if outline is not None else 0)

    def ellipse(self, box, fill=None, outline=INK, width=3):
        cx, cy, a, b = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
        self.poly([(cx + a * math.cos(q * math.tau / 24), cy + b * math.sin(q * math.tau / 24)) for q in range(24)], fill, outline, width)


def still(b, im, key, box=(400, 262, 1520, 890), t0=0.0, over=None):
    """Archive picture on a card. The caption says what it is and when it was made."""
    a = PICKS[key]
    size = (int(box[2] - box[0]), int(box[3] - box[1]))
    age = max(0.0, b.t - t0)
    if a.get('film'):
        fr = film_frames(ARCH / a['file'])
        src = load(str(fr[min(len(fr) - 1, int((a.get('start', 0) + age / FILM[0]) * F))]))
        img = kenburns(src, size, 0, a.get('zoom', 1.0), a.get('zoom', 1.0), a.get('focus', (.5, .5)))
        if a.get('grey', 1):
            img = ImageOps.grayscale(img).convert('RGB')
    elif a.get('fit'):
        src = load(str(ARCH / a['file']))
        k = 1 + .06 * min(1, age / 7)
        if a.get('crop'):
            c = a['crop']
            src = src.crop((int(c[0] * src.width), int(c[1] * src.height), int(c[2] * src.width), int(c[3] * src.height)))
        full = ImageOps.contain(src, (size[0] * SS, size[1] * SS), Image.LANCZOS)
        img = Image.new('RGB', (size[0] * SS, size[1] * SS), tuple(a.get('bg', WHITE)))
        img.paste(full, ((img.width - full.width) // 2, (img.height - full.height) // 2))
        mx, my = img.width * (1 - 1 / k) / 2, img.height * (1 - 1 / k) / 2
        img = img.resize(img.size, Image.BICUBIC, box=(mx, my, img.width - mx, img.height - my))
    else:
        src = load(str(ARCH / a['file']))
        z0 = a.get('zoom', 1.0)
        img = kenburns(src, size, min(1, age / 7), z0, z0 * 1.13, a.get('focus', (.5, .5)))
    card(Pen(im), box, img, a['caption'], a['credit'], 1 if over == 0 else max(0.0, min(1.0, (b.t - t0) / .7)))


def full(i, k, key, frac=0.0, tag=None, col=INK):
    """A shot that is one large archive picture, with an optional chip."""
    @shot(i, k, frac, 'archive', key)
    def f(b, im):
        still(b, im, key)
        if tag:
            Pen(im).tag((960, 300), tag, b.p(.5), col, 36)


SIDE = (1250, 330, 1830, 800)   # card beside a drawing
LEFT = (90, 330, 670, 800)


def dial(pen, c, r, val, top, unit, u=1.0, step=10):
    if u <= 0:
        return
    pen.circle(c, r, fill=WHITE, width=9)
    n = int(top / step)
    for k in range(n + 1):
        a = math.radians(140 + 260 * k / n)
        big = k % 2 == 0
        pen.line([(c[0] + r * (.76 if big else .84) * math.cos(a), c[1] + r * (.76 if big else .84) * math.sin(a)),
                  (c[0] + r * .92 * math.cos(a), c[1] + r * .92 * math.sin(a))], INK, 5 if big else 3, round_=False)
        if big:
            pen.text((c[0] + r * .6 * math.cos(a), c[1] + r * .6 * math.sin(a)), str(k * step), 'bold', int(r * .13))
    a = math.radians(140 + 260 * val / top)
    pen.line([(c[0] - r * .15 * math.cos(a), c[1] - r * .15 * math.sin(a)), (c[0] + r * .74 * math.cos(a), c[1] + r * .74 * math.sin(a))], RED, 11)
    pen.circle(c, r * .08, fill=INK, outline=None)
    pen.text((c[0], c[1] + r * .5), str(round(val)), 'bold', int(r * .3), RED)
    pen.text((c[0], c[1] + r * .74), unit, 'bold', int(r * .13), MUT)


def clock(pen, c, r, minutes, u=1.0):
    if u <= 0:
        return
    pen.circle(c, r, fill=WHITE, width=9)
    for k in range(12):
        a = k * math.pi / 6
        pen.line([(c[0] + r * .8 * math.cos(a), c[1] + r * .8 * math.sin(a)), (c[0] + r * .92 * math.cos(a), c[1] + r * .92 * math.sin(a))], INK, 6, round_=False)
    for ang, ln, w in ((minutes / 720 * math.tau, .5, 13), (minutes / 60 * math.tau, .74, 8)):
        pen.line([c, (c[0] + r * ln * math.sin(ang), c[1] - r * ln * math.cos(ang))], INK, w)
    pen.circle(c, r * .07, fill=RED, outline=None)


def stopwatch(pen, c, r, sec, u=1.0, label=None):
    if u <= 0:
        return
    pen.rect((c[0] - r * .1, c[1] - r * 1.25, c[0] + r * .1, c[1] - r * .95), fill=METAL, width=5)
    pen.circle(c, r, fill=WHITE, width=10)
    for k in range(60):
        a = k * math.pi / 30
        pen.line([(c[0] + r * (.8 if k % 5 == 0 else .87) * math.cos(a), c[1] + r * (.8 if k % 5 == 0 else .87) * math.sin(a)),
                  (c[0] + r * .92 * math.cos(a), c[1] + r * .92 * math.sin(a))], INK, 5 if k % 5 == 0 else 2, round_=False)
    a = sec / 60 * math.tau
    pen.line([c, (c[0] + r * .76 * math.sin(a), c[1] - r * .76 * math.cos(a))], RED, 9)
    pen.circle(c, r * .07, fill=INK, outline=None)
    pen.text((c[0], c[1] + r * .42), label or f'{int(sec)} s', 'bold', int(r * .24), INK)


def molecules(pen, b, box, n, seed=0, speed=1.0, r=8, col=AIR, drift=0.0):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if w <= 4 or h <= 4:
        return
    for k in range(n):
        x = x0 + (((k + seed * 13) * .754878 + .05 * H(k)) % 1 * w + b.T * drift) % w
        y = y0 + ((k + seed * 13) * .56984 + .1 * H(k + 9)) % 1 * h
        pen.circle((x + 5 * math.sin(b.T * 4 * speed + k), y + 5 * math.cos(b.T * 3.3 * speed + k * 1.7)), r, fill=col, outline=None)


def house_icon(pen, x, y, s=1.0, b=None, on=True):
    pen.rect((x + 22 * s, y - 118 * s, x + 44 * s, y), fill=BRICK, width=3)
    pen.rect((x - 40 * s, y - 62 * s, x + 26 * s, y), fill=mix(BRICK, TOOL, .2), width=3)
    pen.poly([(x - 47 * s, y - 60 * s), (x - 7 * s, y - 88 * s), (x + 33 * s, y - 60 * s)], fill=DARK, width=3)
    pen.rect((x - 20 * s, y - 40 * s, x + 6 * s, y), fill=SKY, width=2)
    if b and on:
        for k in range(3):
            v = (b.T * .5 + k / 3) % 1
            pen.circle((x + 33 * s + 30 * v * s, y - 126 * s - 34 * v * s), (6 + 14 * v) * s, fill=(140, 142, 140, int(170 * (1 - v))), outline=None)


def pipe_cut(pen, b, y0, y1, xp, x0=-60, x1=1980, thin=.85, n=210, open_left=True, bar=None):
    """Lengthwise cut of the pipe with the plug at xp: full air behind it, thin air ahead."""
    pen.rect((x0, y0, x1, y1), fill=WHITE, width=0, outline=None)
    for k in range(n):
        ax = x0 + 10 + (k * .754878 + .05 * H(k)) % 1 * (x1 - x0 - 20)
        ay = y0 + 26 + (k * .56984 + .1 * H(k + 9)) % 1 * (y1 - y0 - 52)
        if ax > xp - 26:
            if (k % 20) / 20 < thin:
                continue
            ax = xp + 50 + (ax - xp + b.T * 140) % max(40, x1 - xp - 60)
        pen.circle((ax + 4 * math.sin(b.T * 5 + k), ay + 4 * math.cos(b.T * 4 + k)), 9, fill=AIR, outline=None)
    for ya, yb in ((y0 - 20, y0 + 4), (y1 - 4, y1 + 20)):
        pen.rect((x0, ya, x1, yb), fill=DARK, width=4)
    pen.rect((xp - 30, y0 + 6, xp + 30, y1 - 6), fill=INK, radius=10, outline=None)
    pen.rect((xp - 10, y0 + 6, xp + 6, y1 - 6), fill=METAL, outline=None)


def hill(im, b, deg=7, x=960, d=None, car=True, zoom=1.0, load_=1, about=(960, 760), sx=1.35, shift=True):
    """The train on the hill, seen along the slope. d is the distance run."""
    d = b.t * 150 if d is None else d
    flat = Pen(im)
    flat.rect((-20, 200, 1940, 1100), fill=mix(SKY, BG, .3), outline=None)
    for col, h, w, sp, base in ((HILL, 190, 700, .25, 660), (HILL2, 120, 520, .5, 760)):
        for k in range(7):
            cx = (k * w * .8 - d * sp) % (w * 5.6) - w * .6
            flat.poly([(cx + w * i / 24 - w / 2, base + 200 - (h + (k * 53) % 40 + 170) * math.sin(math.pi * i / 24) ** 1.3) for i in range(25)], fill=col, outline=None)
    pen = RPen(im, deg, about, zoom, about, about)
    y = about[1] + 40
    pen.poly([(-600, y), (2600, y), (2600, y + 900), (-600, y + 900)], fill=EARTH, outline=None)
    for k in range(70):
        xx, yy = (k * 173.3 - d) % 3000 - 500, y + 150 + (k * 67.7) % 300
        pen.circle((xx, yy), 9 + k % 5, fill=mix(EARTH, WOOD, .35), outline=None)
    pipe_side(pen, y + 6, -600, 2600, shift=d)
    track(pen, y - 30, -600, 2600, shift=d)
    if car:
        for n in range(load_):
            carriage(pen, x - n * 440 * sx, y - 30, d, sx)
            if n:
                pen.line([(x - n * 440 * sx + 226 * sx, y - 30 - 53 * sx), (x - (n - 1) * 440 * sx - 226 * sx, y - 30 - 53 * sx)], INK, 9)
        pen.line([(x + 60 * sx, y - 90), (x + 60 * sx, y + 30)], INK, 17)
    return pen, flat


# ---------------------------------------------------------------- 0
@shot(0, 0)
def f(b, im):
    pen, flat = hill(im, b, 8, lerp(700, 860, b.u), load_=2, zoom=b.z(1.0, 1.08))
    flat.tag((960, 290), 'NO ENGINE ON THIS TRAIN', b.at(0, .45), RED, 44)
    for k, w in enumerate(('NO SMOKE', 'NO ROPE', 'NO HORSES')):
        flat.tag((420 + k * 540, 930), w, b.at(1, .02 + k * .3, .4), INK, 38)


@shot(0, 2)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.3), (900, 700), (900, 660))
    x = lerp(820, 900, b.u)
    valve_side(pen, b.sc, x)
    pen.line([(x, 440), (x, 808)], mix(RED, GOLD, .5 + .5 * math.sin(b.T * 7)), 14)
    pen.leader((420, 330), (x, 600), 'AN IRON BAR', b.p(.2), RED, 42)
    pen.leader((1560, 330), (x + 640, 712), 'A PIPE', b.p(1.5), INK, 42)


@shot(0, 3)
def f(b, im):
    pen = Pen(im)
    d = b.t * 900
    scenery(pen, b.sc, 800, d)
    pipe_side(pen, 822, shift=d)
    track(pen, 784, shift=d)
    x = lerp(300, 760, ease(b.u * 1.4))
    carriage(pen, x, 784, d, 1.35)
    for k in range(12):
        yy, xx = 480 + (k * 53) % 300, (k * 331 - b.t * 1900) % 2300 - 200
        pen.line([(xx, yy), (xx + 190, yy)], WHITE, 5, round_=False)
    dial(pen, (1530, 500), 210, 62 * ease(b.t / 2.2), 80, 'MPH', b.p(0))
    pen.tag((560, 330), 'SO HOW?', b.at(4), RED, 66)


def plan(pen, b, x=None, leather=False, leak=0.0, y=626, flapcol=LEATHER, plates=0.0):
    """Track seen from above: rails, sleepers, pipe and slot."""
    pen.rect((-300, 200, 2220, 1100), fill=EARTH, outline=None)
    for xx in range(-270, 2200, 190):
        pen.rect((xx, 330, xx + 74, 920), fill=WOOD, width=4)
    for yy in (380, 838):
        pen.rect((-300, yy, 2220, yy + 34), fill=DARK, width=4)
        pen.rect((-300, yy + 10, 2220, yy + 20), fill=mix(DARK, SHINE, .5), outline=None)
    pen.rect((-300, y - 106, 2220, y + 104), fill=DARK, width=6)
    pen.rect((-300, y - 78, 2220, y - 60), fill=mix(DARK, SHINE, .4), outline=None)
    for xx in range(-270, 2200, 380):
        pen.rect((xx, y - 118, xx + 26, y + 116), fill=mix(DARK, INK, .5), width=4)
    pen.rect((-300, y - 16, 2220, y + 16), fill=INK, outline=None)


@shot(0, 5)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.25), (960, 626), (960, 626))
    plan(pen, b)
    v = b.p(.5, 1.6)
    pen.line([(-100, 626), (-100 + 2200 * ease(v), 626)], RED, 9, round_=False)
    pen.tag((960, 285), 'THE SLOT, SEEN FROM ABOVE', b.p(.3), RED, 38)
    x = lerp(200, 1300, b.u)
    pen.rect((x - 40, 604, x + 40, 648), fill=METAL, width=4)


@shot(0, 6, kind='archive', key='pipe1')
def f(b, im):
    still(b, im, 'pipe1')
    pen = Pen(im)
    pen.tag((960, 300), 'A LEAK HERE STOPS THE TRAIN', b.p(.4), RED, 36)


@shot(0, 7)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=EARTH, outline=None)
    xp = lerp(560, 1150, ease(b.u))
    pipe_cut(pen, b, 420, 800, xp)
    for k in range(4):
        a = xp - 330 + (b.T * 160 + k * 40) % 110
        pen.arrow((a, 480 + k * 86), (xp - 46, 480 + k * 86), RED, 16, 1, 42)
    pen.tag((420, 320), 'ORDINARY AIR', b.p(.3), TEAL, 48)


def table(pen, b, y=720):
    pen.rect((460, y, 1460, y + 36), fill=WOOD, width=5)
    for x in (520, 1360):
        pen.rect((x, y + 36, x + 40, 1100), fill=WOOD, width=5)
    pen.rect((800, y - 110, 900, y), fill=WHITE, width=5, radius=10)
    pen.arc((905, y - 58), 28, -90, 90, INK, 8)
    pen.ellipse((1020, y - 46, 1250, y - 4), fill=WHITE, width=5)
    pen.circle((1100, y - 48), 34, fill=RED, width=4)
    pen.circle((1160, y - 46), 34, fill=GOLD, width=4)


@shot(0, 8)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.1), (960, 700), (960, 700))
    pen.rect((-200, 100, 2200, 1200), fill=mix(BG, TOOL, .25), outline=None)
    pen.rect((-200, 980, 2200, 1300), fill=mix(WOOD, BG, .4), outline=None)
    table(pen, b)
    for k in range(9):
        x = 500 + k * 116
        o = (b.T * 90 + k * 23) % 50
        pen.arrow((x, 380 + o), (x, 560 + o), AIR, 10, b.p(.2 + k * .06), 28)
    pen.tag((960, 300), 'THE SAME AIR', b.p(.7), TEAL, 44)


# ---------------------------------------------------------------- 1
@shot(1, 0)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.12), (960, 660), (960, 660))
    pen.rect((-200, 100, 2200, 1200), fill=SKY, outline=None)
    molecules(pen, b, (820, 240, 1100, 780), 70, r=9)
    pen.rect((820, 200, 1100, 800), fill=None, outline=AIR, width=5)
    pen.rect((500, 800, 1420, 860), fill=WOOD, width=5)
    pen.rect((820, 790, 1100, 812), fill=RED, width=5)
    pen.tag((960, 930), 'ONE SQUARE INCH', b.p(1.2), RED, 38)
    v = b.p(3.2)
    if v:
        pen.poly([(1140, 800), (1172, 660), (1368, 660), (1400, 800)], fill=DARK, width=6)
        pen.circle((1270, 628), 38, width=14)
        pen.text((1270, 735), '15 LB', 'bold', 54, WHITE)
    pen.tag((400, 420), 'THE AIR ABOVE IT', b.p(2.0), TEAL, 34)


@shot(1, 1)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=SKY, outline=None)
    gone = b.at(2, .25, 1.0)
    x = 960 + 420 * ease(b.at(2, .55, 1.6))
    molecules(pen, b, (60, 260, x - 160, 980), 90, 1)
    if gone < 1:
        molecules(pen, b, (x + 160, 260, 1860, 980), int(80 * (1 - gone)), 2)
    pen.circle((x, 620), 150, fill=GOLD, width=8)
    pen.circle((x - 50, 570), 36, fill=mix(GOLD, WHITE, .6), outline=None)
    for k in range(12):
        a = k * math.pi / 6
        right = math.cos(a) > .3
        if right and gone > .8:
            continue
        o = 14 * math.sin(b.T * 6 + k)
        r0, r1 = 300 + o, 172
        pen.arrow((x + r0 * math.cos(a), 620 + r0 * math.sin(a)), (x + r1 * math.cos(a), 620 + r1 * math.sin(a)), AIR if not (right and gone) else MUT, 10, b.p(.1 + k * .04), 28)
    pen.tag((960, 290), 'EVERY SIDE AT ONCE', b.p(.6) if b.at(2) == 0 else 0, TEAL, 40)
    pen.tag((1680, 400), 'AIR TAKEN AWAY', gone, RED, 38)
    pen.tag((420, 330), 'THIS SIDE WINS', b.at(2, .6), TEAL, 38)


def straw_scene(pen, b, slit=False, rise=0.0, push=0.0):
    pen.rect((-200, 100, 2200, 1200), fill=mix(BG, TOOL, .18), outline=None)
    pen.rect((-200, 900, 2200, 1300), fill=WOOD, width=5)
    pen.poly([(640, 560), (1040, 560), (1000, 900), (680, 900)], fill=(236, 240, 236), width=7)
    lev = 640 + 30 * rise
    pen.poly([(651, lev), (1029, lev), (999, 896), (681, 896)], fill=(196, 120, 60), outline=None)
    pen.line([(651, lev), (1029, lev)], mix((196, 120, 60), INK, .4), 5)
    sx = lambda y: 860 + (870 - y) * .32
    pts = [(sx(y), y) for y in (870, 330)]
    pen.line(pts, INK, 50, round_=False)
    pen.line(pts, WHITE, 40, round_=False)
    top = lerp(lev, 340, rise)
    pen.line([(sx(866), 866), (sx(top), top)], (196, 120, 60), 34, round_=False)
    if slit:
        pen.line([(sx(600) + 10, 600), (sx(350) + 10, 350)], INK, 10, round_=False)
    # lips
    pen.poly([(sx(330) - 60, 300), (sx(330) - 6, 276), (sx(330) + 60, 268), (sx(330) + 90, 300), (sx(330) + 40, 336), (sx(330) - 20, 338)], fill=(196, 104, 92), width=5)
    for k in range(5):
        x = 690 + k * 78
        if abs(x - 930) < 30:
            continue
        o = (b.T * 60 + k * 17) % 34
        pen.arrow((x, 470 + o), (x, 590 + o), AIR, 10, push, 26)
    return sx


@shot(1, 3)
def f(b, im):
    rise = ease((b.sc.t - b.sc.at(5, .1)) / 3.5)
    pen = Pen(im, b.z(1.0, 1.1), (900, 600), (900, 600))
    straw_scene(pen, b, rise=max(0, rise), push=b.at(5, .3))
    pen.arrow((1300, 640), (1300, 360), RED, 14, b.at(4, 0), 36) if b.at(4) > .3 and b.at(5) < .2 else None
    pen.cross((1300, 500), 90, b.at(4, .45), width=16) if b.at(5) < .2 else None
    pen.tag((1500, 500), 'NOT PULLED', b.at(4, .4) if b.at(5) < .2 else 0, RED, 40)
    pen.tag((1450, 330), 'THIN AIR IN HERE', b.at(5, .1), RED, 36)
    pen.tag((380, 520), 'OUTSIDE AIR PUSHES', b.at(5, .45), TEAL, 36)


@shot(1, 6)
def f(b, im):
    pen = Pen(im)
    k = ease((b.t - .4) / 2.2)
    pen.rect((-20, 200, 1940, 1100), fill=mix(mix(BG, TOOL, .18), EARTH, k), outline=None)
    h = lerp(20, 112, k)
    for x in range(20, 1920, 170):
        if k > .5:
            pen.rect((x, 820, x + 60, 850), fill=WOOD, width=4)
    if k > .5:
        pen.rect((-20, 800, 1940, 820), fill=DARK, width=4)
    pen.rect((-20, 620 - h, 1940, 620 + h), fill=mix(WHITE, DARK, k), width=6)
    pen.rect((-20, 620 - h * .7, 1940, 620 - h * .5), fill=mix(WHITE, SHINE, .5), outline=None)
    if k > .8:
        for x in range(200, 1900, 420):
            pen.rect((x, 620 - h - 12, x + 30, 620 + h + 12), fill=mix(DARK, INK, .5), width=4)
    pen.tag((960, 320), 'A STRAW' if k < .4 else 'AN IRON STRAW', 1, INK, 44)
    v = b.p(3.2)
    if v:
        pen.arrow((960, 620), (960, 512), WHITE, 8, v, 24)
        pen.arrow((960, 620), (960, 728), WHITE, 8, v, 24)
        pen.tag((1160, 620), '15 INCHES', v, RED, 42)


@shot(1, 7)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.1), (900, 610), (900, 610))
    pen.rect((-200, 100, 2200, 1200), fill=EARTH, outline=None)
    pen.rect((520, 430, 2100, 790), fill=WHITE, width=0, outline=None)
    molecules(pen, b, (540, 450, 1960, 770), 90, 3)
    for ya, yb in ((408, 432), (788, 812)):
        pen.rect((520, ya, 2100, yb), fill=DARK, width=4)
    xp = lerp(120, 760, ease((b.t - .3) / 2.4))
    pen.rect((xp - 40, 440, xp + 40, 780), fill=INK, radius=12, outline=None)
    pen.rect((xp - 14, 440, xp + 10, 780), fill=METAL, outline=None)
    pen.line([(xp - 300, 610), (xp - 40, 610)], INK, 26)
    for k in (-1, 1):
        pen.rect((xp - 46, 610 + k * 172 - 6, xp + 46, 610 + k * 172 + 6), fill=LEATHER, width=2)
    pen.leader((1240, 310), (xp + 20, 520), 'PISTON: THE PLUG', b.p(1.4), RED, 42)
    pen.leader((420, 930), (xp, 782), 'FITS CLOSELY', b.p(2.8), INK, 34)


@shot(1, 8)
def f(b, im):
    pen = Pen(im)
    y = 740
    scenery(pen, b.sc, y + 12)
    engine_house(pen, b.sc, 1480, y + 176)
    em = b.at(9, .05, 2.4)
    pen.rect((-40, y + 20, 1484, y + 180), fill=WHITE, width=10)
    for k in range(170):
        ax, ay = -20 + (k * .754878 + .05 * H(k)) % 1 * 1480, y + 46 + (k * .56984 + .1 * H(k + 9)) % 1 * 108
        if (k % 20) / 20 < .8 * em:
            continue
        if em:
            ax = (ax + b.T * 150) % 1480
        pen.circle((ax, ay + 3 * math.sin(b.T * 5 + k)), 8, fill=AIR, outline=None)
    for k in range(4):
        xx = (b.T * 170 + k * 330) % 1320
        pen.arrow((xx, y + 100), (xx + 90, y + 100), RED, 12, b.at(9, .05), 32)
    pen.leader((1060, 330), (1560, 640), 'STEAM ENGINE AND PUMP', b.p(.8), INK, 36)
    pen.tag((560, 640), 'AIR DRAWN OUT', b.at(9, .2), RED, 40)


@shot(1, 10)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 520)
    pen.rect((420, 500, 1960, 830), fill=WHITE, width=0, outline=None)
    for k in range(80):
        v = (b.T * .35 + H(k)) % 1
        x = lerp(-60, 1500, v)
        yy = lerp(300 + H(k + 200) * 560, 530 + H(k + 90) * 280, min(1, v * 2.6))
        pen.circle((x, yy), 9, fill=AIR, outline=None)
    for ya, yb in ((478, 502), (828, 852)):
        pen.rect((420, ya, 1960, yb), fill=DARK, width=4)
    pen.rect((1520, 508, 1590, 822), fill=INK, radius=10, outline=None)
    pen.tag((420, 330), 'OPEN TO THE SKY', b.p(.4), TEAL, 44)
    pen.tag((1560, 930), 'THE PLUG', b.p(1.0), INK, 34)


@shot(1, 11)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=EARTH, outline=None)
    xp = lerp(760, 820, b.u) + 640 * ease(b.at(12, 0, 2.0))
    pipe_cut(pen, b, 430, 790, xp)
    for k in range(4):
        a = xp - 330 + (b.T * 150 + k * 40) % 100
        pen.arrow((a, 486 + k * 84), (xp - 46, 486 + k * 84), RED, 15, b.p(1.8), 40)
    pen.tag((1500, 340), 'THIN AIR AHEAD', b.p(.2), RED, 42)
    pen.tag((420, 340), 'FULL AIR BEHIND', b.p(1.3), TEAL, 42)
    pen.tag((960, 930), 'THE PLUG HAS TO MOVE', b.at(12), INK, 42)


@shot(1, 13)
def f(b, im):
    pen = Pen(im, b.z(.98, 1.06), (960, 620), (960, 620))
    pen.rect((-200, 100, 2200, 1200), fill=mix(BG, EARTH, .3), outline=None)
    c, R = (640, 620), 320
    pen.circle(c, R + 36, fill=DARK, width=8)
    pen.circle(c, R, fill=METAL, width=6)
    s, n = 2 * R / 15, 0
    lit = b.at(15, 0, 2.6)
    for i in range(15):
        for j in range(15):
            x, y = c[0] - R + i * s, c[1] - R + j * s
            if math.hypot(x + s / 2 - c[0], y + s / 2 - c[1]) < R - 6:
                n += 1
                on = lit > ((i * 7 + j * 11) % 37) / 37
                pen.rect((x, y, x + s, y + s), fill=GOLD if on else None, outline=INK, width=1.6)
    x0, y0 = c[0] - R + 7 * s, c[1] - R + 7 * s
    v = b.at(14, .25)
    if v and not b.at(15):
        pen.rect((x0, y0, x0 + s, y0 + s), fill=RED, width=3)
    pen.leader((1360, 420), (x0 + s, y0 + s / 2), 'ONE SQUARE INCH: 7 LB', v, RED, 42)
    pen.tag((1360, 320), 'HALF THE AIR PUMPED OUT', b.at(14), TEAL, 34)
    pen.tag((1360, 600), 'MORE THAN 170 SQUARE INCHES', b.at(15, .2), INK, 38)
    pen.tag((640, 285), 'THE FACE OF THE PLUG', b.p(.3) if not b.at(14) else 0, INK, 38)


@shot(1, 16)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=EARTH, outline=None)
    xp = lerp(500, 760, b.u)
    pipe_cut(pen, b, 560, 860, xp, n=260)
    for k in range(5):
        a = xp - 330 + (b.T * 170 + k * 40) % 100
        pen.arrow((a, 598 + k * 56), (xp - 44, 598 + k * 56), RED, 13, 1, 34)
    v = min(1, b.t / 2.4)
    pen.tag((960, 330), f'{int(170 * ease(v))} SQ IN  x  7 LB', b.p(0), INK, 44)
    pen.tag((960, 440), f'{int(1200 * ease((b.t - .8) / 2)):,} LB OF PUSH', b.p(.8), RED, 62)
    pen.tag((1500, 940), 'AS LONG AS THE PUMP KEEPS UP', b.at(16, .6), TEAL, 32)


full(1, 17, 'house', tag='THE ENGINE STAYS AT HOME')


@shot(1, 18, .35)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 760)
    pipe_side(pen, 782)
    track(pen, 744)
    house_icon(pen, 1640, 760, 3.0, b)
    x = lerp(360, 900, b.u)
    carriage(pen, x, 744, x, 1.2)
    for k in range(6):
        xx = (b.T * 260 + k * 170) % 1000
        if xx < x - 60:
            pen.arrow((xx - 60, 826), (xx + 40, 826), WHITE, 13, 1, 34)
    pen.tag((640, 330), 'ONLY THE PUSH TRAVELS', b.p(.4), RED, 44)


@shot(1, 19)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.15), (760, 700), (760, 680))
    cross_section(pen, b.sc, cx=760, cy=820, arm=False, flap=0, piston=True)
    pen.leader((1560, 850), (800, 830), 'PLUG INSIDE', b.p(.3), RED, 42)
    pen.leader((1560, 420), (1180, 360), 'TRAIN OUTSIDE', b.p(1.7), TEAL, 42)
    v = b.at(20, .1)
    if v:
        o = 8 * math.sin(b.T * 6)
        pen.dashed((760, 660), (760, 500), RED, 14, 26, 14, b.T * 40)
        pen.text((880, 590 + o), '?', 'serifb', 150, RED)


# ---------------------------------------------------------------- 2
@shot(2, 0)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.12), (760, 700), (760, 690))
    v = b.p(.5, 2.0)
    cross_section(pen, b.sc, cx=760, cy=820, arm=v > .95, flap=.62 * ease(v))
    if v <= .95:
        pen.line(part([(794, 528), (794, 596), (760, 644), (760, 820)], ease(v)), INK, 24)
    pen.leader((1540, 560), (790, 570), 'THE BAR', b.p(1.2), RED, 46)


@shot(2, 1)
def f(b, im):
    u = ease((b.t - 2.6) / 2)
    pen = Pen(im, lerp(1.0, 3.0, 1 - u), (960, 626), (960, 626))
    plan(pen, b)
    pen.line([(-300, 610), (2220, 610)], RED, 3, round_=False)
    pen.line([(-300, 642), (2220, 642)], RED, 3, round_=False)
    flat = Pen(im)
    if b.t < 3.2:
        flat.arrow((960, 480), (960, 576), WHITE, 8, b.p(.6), 24)
        flat.arrow((960, 772), (960, 676), WHITE, 8, b.p(.6), 24)
    flat.tag((960, 300), '2 1/2 INCHES WIDE', b.p(.8), RED, 46)
    flat.tag((960, 955), 'THE WHOLE LENGTH OF THE LINE', b.p(4.2), INK, 40)


@shot(2, 2)
def f(b, im):
    pen = Pen(im, b.z(1.1, 1.25), (960, 520), (960, 560))
    sx = straw_scene(pen, b, slit=True, rise=0, push=0)
    for k in range(14):
        v = (b.T * .8 + k / 14) % 1
        yy = 380 + (k * 47) % 200
        x = lerp(sx(yy) + 330, sx(yy) + 12, v)
        pen.circle((x, yy), 9, fill=AIR, outline=None)
    pen.leader((560, 420), (sx(450) + 6, 450), 'A SLIT', b.p(.7), RED, 42)
    pen.tag((1420, 700), 'NOTHING BUT AIR', b.at(3), TEAL, 42)


@shot(2, 4, .14, kind='archive', key='valve')
def f(b, im):
    still(b, im, 'valve', (150, 262, 780, 890))
    pen = Pen(im)
    for k, (n, w) in enumerate((('SAMUEL CLEGG', 'gas engineer'), ('JACOB SAMUDA', 'engineer'), ('JOSEPH SAMUDA', 'engineer'))):
        v = b.p(.6 + k * 1.3)
        if v:
            y = 370 + k * 170
            pen.rect((960, y - 56, 1760, y + 64), fill=WHITE, width=4, radius=8)
            pen.text((1000, y - 14), n, 'serifb', 46, INK, 'lm')
            pen.text((1000, y + 32), w, 'serif', 30, MUT, 'lm')
    pen.tag((1360, 860), 'PATENT DATED 1838', b.p(4.4), RED, 34)


def flap_iso(pen, b, lay=1.0, plates=0.0, grease=0.0, x0=150, x1=1770, y=600, black=0.0, lift=0.0, crack=0.0):
    """The leather flap lying over the slot, seen from above and a little to the side."""
    pen.rect((-300, 200, 2220, 1100), fill=EARTH, outline=None)
    pen.rect((-300, y - 210, 2220, y + 230), fill=DARK, width=7)
    pen.rect((-300, y - 170, 2220, y - 140), fill=mix(DARK, SHINE, .45), outline=None)
    pen.rect((-300, y - 34, 2220, y + 34), fill=INK, outline=None)
    col = mix(LEATHER, (46, 40, 42), black)
    xe = lerp(x0 - 460, 2220, lay)
    pen.rect((-300, y - 100, xe, y + 84), fill=col, width=5)
    for k in range(60):
        xx = -280 + k * 42
        if xx < xe - 20:
            pen.line([(xx, y - 80 + (k * 37) % 150), (xx + 18, y - 78 + (k * 37) % 150)], mix(col, INK, .3), 3, round_=False)
    pen.rect((-300, y - 126, min(xe, 2220), y - 92), fill=METAL, width=4)
    for k in range(16):
        xx = -250 + k * 160
        if xx < xe:
            pen.circle((xx, y - 109), 11, fill=mix(METAL, DARK, .5), width=3)
    n = 0
    for k in range(9):
        xx = -260 + k * 280
        v = ease(plates * 9 - k) if plates < 1 else 1
        if v > 0:
            n += 1
            yy = y - 62 - 120 * (1 - v)
            pen.rect((xx, yy, xx + 262, yy + 118), fill=mix(METAL, (150, 92, 60), .75 * black), width=5, radius=6)
            for r in (30, 232):
                pen.circle((xx + r, yy + 59), 10, fill=mix(METAL, DARK, .6), width=3)
    if grease:
        pen.line([(-300, y + 88), (lerp(-300, 2220, ease(grease)), y + 88)], GOLD, 22, round_=False)
        pen.line([(-300, y + 82), (lerp(-300, 2220, ease(grease)), y + 82)], mix(GOLD, WHITE, .6), 6, round_=False)


@shot(2, 5)
def f(b, im):
    pen = Pen(im, b.z(1.12, 1.0), (960, 600), (960, 610))
    flap_iso(pen, b, lay=ease((b.t - .3) / 3.0))
    pen.tag((500, 330), 'LEATHER FLAP', b.p(1.0), RED, 44)
    pen.leader((1400, 330), (1240, 492), 'HINGED ALONG ONE SIDE', b.at(6, .2), INK, 36)
    pen.leader((960, 940), (960, 640), 'SLOT UNDERNEATH', b.at(6, .6), INK, 34)


@shot(2, 7)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.1), (960, 600), (960, 610))
    flap_iso(pen, b, plates=min(1, b.t / 1.6), grease=b.at(8, .1, 1.4))
    pen.tag((560, 330), 'IRON PLATES', b.p(.3), RED, 46)
    pen.leader((1360, 930), (1240, 688), 'GREASE SEALS THE EDGE', b.at(8, .2), INK, 38)


def lid_closed(pen, b, xbar, y=690):
    pen.rect((-300, y - 20, 2220, 1300), fill=EARTH, outline=None)
    pen.rect((-300, y, 2220, y + 230), fill=DARK, width=6)
    pen.rect((-300, y + 34, 2220, y + 200), fill=WHITE, width=4)
    pen.rect((-300, y - 26, 2220, y - 2), fill=LEATHER, width=4)
    for k in range(18):
        pen.rect((-290 + k * 140, y - 40, -164 + k * 140, y - 26), fill=METAL, width=3)


@shot(2, 9)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.12), (960, 640), (960, 640))
    lid_closed(pen, b, 0)
    q = (b.t % 1.5) / 1.5
    y = 640 - 90 * abs(math.sin(q * math.pi)) if b.at(10) < .9 else 560
    molecules(pen, b, (-200, 736, 2100, 880), 60)
    carriage(pen, 960, y - 60, 0, 1.2)
    pen.rect((944, y - 130, 976, y + 6), fill=INK, outline=None)
    if q > .85 or q < .12:
        for a in range(200, 341, 28):
            w = math.radians(a)
            pen.line([(960 + 40 * math.cos(w), 650 + 40 * math.sin(w)), (960 + 90 * math.cos(w), 650 + 90 * math.sin(w))], RED, 7)
    pen.tag((400, 560), 'SHUT LID, NO WAY IN', b.p(.4), RED, 38)
    pen.tag((1500, 560), 'SO WHERE DOES IT OPEN?', b.at(10, .1), INK, 38)


@shot(2, 11)
def f(b, im):
    pen = Pen(im, 1.0)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, SKY, .5), outline=None)
    y = 640
    v = b.p(.2, 1.0)
    dx = lerp(-900, 0, ease(v))
    pen.line([(560 + dx, y), (1360 + dx, y)], INK, 30)
    pen.rect((1340 + dx, y - 150, 1410 + dx, y + 150), fill=INK, radius=14, outline=None)
    pen.rect((1366 + dx, y - 150, 1386 + dx, y + 150), fill=METAL, outline=None)
    pen.line([(560 + dx, y + 8), (560 + dx, y - 260)], INK, 34)
    for xx, r, yy in ((800, 46, y - 60), (960, 38, y - 44)):
        pen.line([(xx + dx, y), (xx + dx, yy)], DARK, 14)
        wheel(pen, xx + dx, yy, r, b.T * 2)
    if b.at(12):
        pen.leader((1560, 380), (1376, 520), 'PLUG AT THE FRONT', b.at(12, .1), RED, 40)
        w = b.at(12, .5)
        if w:
            pen.line([(560, 850), (lerp(560, 1376, ease(w)), 850)], TEAL, 6)
            for xx in (560, 1376):
                pen.line([(xx, 830), (xx, 870)], TEAL, 6)
            pen.tag((960, 910), 'ABOUT 10 FEET', w, TEAL, 40)
    pen.leader((330, 330), (560, 430), 'BAR AT THE BACK', b.at(13, .1), RED, 40)


@shot(2, 14)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.08), (900, 660), (900, 660))
    x = lerp(700, 800, b.u)
    lift, xp, ry = valve_side(pen, b.sc, x)
    k = .5 + .5 * math.sin(b.T * 5)
    pen.leader((330, 330), (x + 40, 600), 'OPENS HERE', b.p(.7), RED, 44)
    pen.leader((1590, 330), (xp + 240, 676), 'STAYS SHUT HERE', b.p(2.2), INK, 40)
    pen.leader((380, 960), (x - 300, 820), 'AIR INSIDE ALREADY', b.p(3.4), TEAL, 36)
    pen.tag((1300, 960), 'NOTHING LOST', b.at(15), TEAL, 40)


@shot(2, 16)
def f(b, im):
    x = lerp(520, 980, b.u)
    pen = Pen(im, 1.75, (x + 60, 700), (900, 640))
    lift, xp, ry = valve_side(pen, b.sc, x)
    fl = Pen(im)
    if b.at(18) < .3:
        pen.leader((1500, 320), (x + 62, 660), 'WHEELS LIFT THE FLAP', b.at(17, .1), RED, 40)
    else:
        pen.leader((430, 320), (x, 610), 'BAR SLIDES THROUGH', b.at(18, .1), RED, 40)


@shot(2, 19)
def f(b, im):
    x = lerp(980, 1560, b.u)
    pen = Pen(im, 1.75, (x - 330, 690), (960, 640))
    lift, xp, ry = valve_side(pen, b.sc, x)
    pen.leader((1240, 330), (x - 300, ry), 'PRESSED SHUT', b.at(19, .4), RED, 42)
    # heater: a long hot iron pulled behind
    hx = x - 560
    pen.line([(hx, 470), (hx, 640)], DARK, 12)
    k = .5 + .5 * math.sin(b.T * 8)
    pen.rect((hx - 90, 640, hx + 90, 672), fill=mix(RED, GOLD, k * .5), width=4, radius=8)
    for j in range(4):
        v = (b.T * .9 + j / 4) % 1
        pen.circle((hx - 60 + j * 40, 630 - 60 * v), 5 + 7 * v, fill=(160, 150, 140, int(180 * (1 - v))), outline=None)
    pen.leader((1500, 900), (hx + 40, 660), 'HEATER SOFTENS THE GREASE', b.at(20, .1), INK, 38)


@shot(2, 21)
def f(b, im):
    x = lerp(120, 300, b.u)
    pen = Pen(im, 1.0, (960, 640), (960, 640))
    lift, xp, ry = valve_side(pen, b.sc, x)
    pen.rect((xp + 60, 640, 1990, 716), fill=None, outline=RED, width=7)
    pen.tag((1330, 560), 'LID NOT MOVED', b.p(.3), RED, 44)
    pen.tag((1330, 960), 'PIPE STAYS EMPTY', b.p(2.4), TEAL, 40)


@shot(2, 22)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.5), (960, 580), (960, 610))
    flap_iso(pen, b, plates=1, grease=1)
    k = .5 + .5 * math.sin(b.T * 5)
    for j in (3, 4):
        xx = -260 + j * 280
        pen.rect((xx, 538, xx + 262, 656), fill=None, outline=mix(RED, GOLD, k), width=10, radius=6)
    Pen(im).tag((960, 310), 'REMEMBER THE IRON PLATES', b.p(.2), RED, 50)


# ---------------------------------------------------------------- 3
full(3, 0, 'carriage2')


@shot(3, 1)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=(228, 220, 198), outline=None)
    th = [(-20, 760), (240, 700), (420, 780), (560, 860), (760, 820), (880, 700), (1060, 640), (1240, 700), (1360, 640), (1520, 700), (1700, 660), (1940, 720)]
    pen.line(th, SEA, 58)
    pen.line(th, mix(SEA, WHITE, .4), 16)
    for k in range(60):
        hx, hy = 1000 + (k * .754878 + .05 * H(k)) % 1 * 540, 440 + k * .56984 % 1 * 160
        pen.rect((hx, hy, hx + 26, hy + 20), fill=mix(BRICK, BG, .5), width=2)
    pen.text((1280, 400), 'LONDON', 'serifb', 54, INK)
    pen.text((1600, 780), 'Thames', 'serif', 34, TEAL)
    pen.line(part([(560, 360), (610, 440), (640, 560)], b.p(1.6, 1.0)), RED, 14)
    pen.leader((420, 620), (612, 450), 'TEST TRACK, 1840', b.p(1.8), RED, 42)
    pen.text((420, 690), 'Wormwood Scrubs', 'serif', 36, INK)


@shot(3, 2)
def f(b, im):
    pen = Pen(im)
    d = b.t * 420
    scenery(pen, b.sc, 760, d)
    pipe_side(pen, 786, shift=d)
    track(pen, 744, shift=d)
    pen.rect((560, 640, 1040, 700), fill=WOOD, width=5)
    for x in (650, 950):
        wheel(pen, x, 708, 36, d / 36)
    for k in range(3):
        pen.rect((610 + k * 130, 560, 730 + k * 130, 640), fill=DARK, width=5)
    pen.tag((800, 600), '5 TONS', b.p(1.6), INK, 40)
    dial(pen, (1500, 500), 190, 30 * ease((b.t - 2.4) / 2), 60, 'MPH', b.p(2.2))
    v = b.p(.2)
    if v:
        pen.circle((330, 470), 120 * ease(v), fill=DARK, width=6)
        pen.circle((330, 470), 98 * ease(v), fill=WHITE, width=4)
        pen.arrow((330, 470), (236, 470), RED, 7, v, 20)
        pen.arrow((330, 470), (424, 470), RED, 7, v, 20)
        pen.tag((330, 640), 'PIPE: 9 INCHES', v, RED, 34)


@shot(3, 3)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.12), (1100, 660), (1100, 660))
    pen.rect((-200, 100, 2200, 1200), fill=SEA, outline=None)
    land = [(1240, 100), (1290, 300), (1190, 350), (980, 330), (800, 360), (690, 430), (660, 500), (760, 570), (900, 610), (1050, 650),
            (1190, 690), (1330, 750), (1350, 800), (1290, 860), (1300, 960), (1340, 1200), (-200, 1200), (-200, 100)]
    pen.poly(land, fill=(226, 217, 192), width=6)
    for (x0, y0, r) in ((420, 850, 90), (610, 900, 70), (830, 880, 80), (1010, 850, 60)):
        for j in range(4):
            pen.line([(x0 - r + j * r * .5, y0 + 18), (x0 - r * .75 + j * r * .5, y0 - 14), (x0 - r * .5 + j * r * .5, y0 + 18)], MUT, 4)
    pen.text((1560, 420), 'Irish Sea', 'serif', 50, TEAL)
    pen.line(part([(590, 540), (700, 600), (860, 650), (1020, 685)], b.at(4, .1, 1.0)), INK, 10)
    pen.line(part([(1020, 685), (1120, 725), (1215, 770), (1275, 812)], b.at(4, .65, 1.2)), RED, 20)
    for p, name, a, v in (((590, 540), 'DUBLIN', (400, 520), b.p(.4)), ((1020, 685), 'KINGSTOWN', (900, 760), b.at(4, .35)),
                          ((1275, 812), 'DALKEY', (1540, 840), b.at(4, .8))):
        if v > 0:
            pen.circle(p, 16, fill=WHITE, width=6)
            pen.tag(a, name, v, INK, 38)
    pen.tag((400, 330), 'IRELAND, 1843', b.at(4), RED, 46)


def dalkey(im, b, x, d, up=True, smoke=True, load_=1):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(SKY, BG, .3), outline=None)
    pen.poly([(-20, 940), (300, 930), (1500, 700), (1940, 690), (1940, 1100), (-20, 1100)], fill=EARTH, outline=None)
    for k in range(70):
        xx, yy = (k * 173.3) % 1940, 0
        g = lerp(960, 760, min(1, max(0, (xx - 300) / 1200)))
        pen.ellipse((xx, g + 50 + (k * 67) % 160, xx + 18, g + 60 + (k * 67) % 160), fill=mix(EARTH, WOOD, .35), outline=None)
    engine_house(pen, b.sc, 1560, 700) if smoke else house_icon(pen, 1640, 700, 2.6)
    q = math.degrees(math.atan2(230, 1200))
    rp = RPen(im, q, (900, 815))
    rp.rect((-20 - 250, 815, 1525, 826), fill=DARK, width=3)
    rp.rect((-20 - 250, 830, 1525, 862), fill=DARK, width=4)
    for n in range(load_):
        carriage(rp, x - n * 250, 815, d, .55)
    return pen, rp


@shot(3, 5)
def f(b, im):
    x = lerp(260, 1240, ease(max(0, b.t - 4.2) / 4.2))
    pen, rp = dalkey(im, b, x, x, load_=3)
    pen.tag((1300, 300), '100 HORSEPOWER AT THE TOP', b.p(1.2), INK, 38)
    if b.at(6):
        for k in range(5):
            xx = (b.T * 200 + k * 260) % 1300
            if xx > x:
                rp.arrow((xx, 846), (xx + 60, 846), WHITE, 9, 1, 24)
    pen.tag((560, 420), 'ALMOST 2 MILES OF PIPE, EMPTIED', b.at(6, .1), RED, 36)


@shot(3, 7)
def f(b, im):
    x = lerp(1240, 420, ease(b.u) ** 1.2)
    pen, rp = dalkey(im, b, x, x, smoke=False, load_=3)
    rp.arrow((x - 780, 700), (x - 960, 700), TEAL, 14, b.p(.6), 40) if x > 900 else None
    pen.tag((900, 330), 'DOWNHILL: IT JUST ROLLS', b.p(.4), TEAL, 46)
    pen.tag((900, 430), 'PUMP OFF', b.at(8), INK, 34)


@shot(3, 9)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, TOOL, .2), outline=None)
    m = 480 + 600 * ease(b.t / 4.4)
    clock(pen, (520, 620), 270, m)
    n = int((m - 480) / 30) + 1
    for k in range(min(n, 21)):
        x, y = 960 + (k % 7) * 125, 440 + (k // 7) * 150
        pen.rect((x, y, x + 92, y + 46), fill=TOOL, width=4, radius=6)
        pen.rect((x + 12, y + 8, x + 42, y + 24), fill=SKY, width=2)
        pen.rect((x + 50, y + 8, x + 80, y + 24), fill=SKY, width=2)
        for w in (22, 70):
            pen.circle((x + w, y + 52), 11, fill=DARK, width=3)
    pen.tag((1370, 330), 'EVERY HALF HOUR, 8 TO 6', b.p(.3), RED, 42)


@shot(3, 10)
def f(b, im):
    x = lerp(260, 1240, ease(b.t / 2.8))
    pen, rp = dalkey(im, b, x, x, load_=2)
    stopwatch(pen, (420, 500), 170, 190 * ease(b.t / 2.8), 1, f'{int(190 * ease(b.t / 2.8)) // 60}:{int(190 * ease(b.t / 2.8)) % 60:02d}')
    pen.tag((980, 320), 'JUST OVER 3 MINUTES', b.p(.9), RED, 44)


@shot(3, 11)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 760)
    pipe_side(pen, 786)
    track(pen, 744)
    k = ease((b.t - .8) / 1.2)
    for n in range(1, 4):
        carriage(pen, 1380 - n * 440 - 900 * k, 744, 900 * k, .95)
    carriage(pen, 1380, 744, 0, .95)
    pen.tag((1000, 340), 'ALMOST NOTHING TO PULL', b.p(1.4), RED, 46)


@shot(3, 12)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.35), (1000, 640), (960, 640))
    scenery(pen, b.sc, 760)
    pipe_side(pen, 786)
    track(pen, 744)
    carriage(pen, 520, 744, 0, 1.3)
    carriage(pen, 1360, 744, 0, 1.3)
    # the student in the front carriage window
    pen.circle((1268, 556), 20, fill=TOOL, width=4)
    pen.rect((1246, 576, 1292, 592), fill=DARK, width=3)
    pen.rect((1250, 526, 1288, 540), fill=INK, outline=None)
    pen.arc((830, 676), 26, 20, 300, INK, 10)
    pen.arc((1050, 676), 26, -120, 160, INK, 10)
    pen.leader((1500, 330), (1268, 540), 'FRANK ELRINGTON', b.at(13, .1), RED, 40)
    pen.leader((560, 330), (940, 680), 'NOT COUPLED', b.at(13, .62), RED, 40)


@shot(3, 14)
def f(b, im):
    pen = Pen(im)
    g = max(0, b.t - 1.7)
    d = 500 * g * g
    scenery(pen, b.sc, 760, d * .3)
    pipe_side(pen, 786, shift=0)
    track(pen, 744)
    carriage(pen, 420, 744, 0, 1.1)
    carriage(pen, 960 + d, 744, d, 1.1)
    for k in range(5):
        xx = (b.T * 240 + k * 380) % 1900
        pen.arrow((xx, 828), (xx + 70, 828), WHITE, 11, 1, 28)
    if g:
        for k in range(7):
            pen.line([(760 + d * .8 - k * 30, 540 + k * 28), (620 + d * .8 - k * 30, 540 + k * 28)], WHITE, 7)
    pen.tag((960, 330), 'PUMP STARTS' if not g else 'GONE WITHOUT THE OTHERS', 1, RED, 46)


@shot(3, 16)
def f(b, im):
    pen = Pen(im)
    d = b.t * 1100
    scenery(pen, b.sc, 800, d)
    pipe_side(pen, 822, shift=d)
    track(pen, 784, shift=d)
    carriage(pen, 960 + 10 * math.sin(b.T * 9), 784, d, .9)
    k = ease(b.t / 4)
    stopwatch(pen, (420, 500), 190, 75 * k, 1, f'{int(75 * k)} s')
    dial(pen, (1500, 500), 210, 84 * ease((b.t - 2.4) / 2), 100, 'MPH', b.p(2.2))
    for j in range(10):
        yy, xx = 470 + (j * 53) % 300, (j * 331 - b.t * 2300) % 2300 - 200
        pen.line([(xx, yy), (xx + 220, yy)], WHITE, 4, round_=False)
    v = b.at(17)
    if v:
        pen.tag((960, 330), 'A CLAIM, NOT A RECORD', v, RED, 50)


@shot(3, 17, .45)
def f(b, im):
    x = lerp(300, 1240, ease(b.t / 3))
    pen, rp = dalkey(im, b, x, x)
    pen.tag((760, 330), 'SAME PUSH, LIGHT LOAD', b.p(.3), TEAL, 46)


full(3, 18, 'express', tag='WHAT EVERY OTHER RAILWAY USED', frac=.54)
