# Pilot 114, "Why chips curl": six narrated scenes, each built in steps tied to the sentences.
import json, math
from pathlib import Path
from PIL import Image
from kit import *

ARCH = HERE / 'archive'
PICKS = json.loads((ARCH / 'picks.json').read_text())['114']

HEADS = [
    ('Why does steel curl?', 'Hard enough for bridges, yet it peels like paper.'),
    ('Metal flows at the edge.', 'A narrow zone of plastic deformation.'),
    ('A curl can become a problem.', 'The chip keeps growing, not always breaking.'),
    ('The groove changes the curl.', 'A small shape on the insert face.'),
    ('The chip changes thickness.', 'Thicker and shorter, the same metal.'),
    ('Why can a tighter curl break?', 'Bending strains the outside of the ribbon.'),
]


def archive(pen, sc, key, box, u, t0):
    """A period print or a period film clip in a frame. t0 = when it appeared."""
    a = PICKS[key]
    size = (int(box[2] - box[0]), int(box[3] - box[1]))
    age = max(0.0, sc.t - t0)
    if a['file'].endswith('.mp4'):
        frames = film_frames(str(ARCH / a['file']))
        src = load(str(frames[min(len(frames) - 1, int((a.get('start', 0) + age) * F))]))
        img = kenburns(src, size, min(1, age / 8), 1.04, 1.1)
    else:
        img = kenburns(load(str(ARCH / a['file'])), size, min(1, age / 7), 1.0, 1.14, a.get('focus', (.5, .5)))
    card(pen, box, img, a['caption'], a['credit'], u)


RAKE, PHI = math.radians(25), math.radians(35)
FLOW = (math.sin(RAKE), -math.cos(RAKE))          # chip flow direction along the rake face
LEFT = (-math.cos(RAKE), -math.sin(RAKE))         # from the rake face into the chip
RATIO = math.cos(PHI - RAKE) / math.sin(PHI)      # chip thickness / uncut thickness, from the shear angle
LAG = math.sin(PHI - RAKE) / math.sin(PHI)        # how far up the flow the shear plane reaches the free side


class Chip:
    """The chip as a band: w=0 is the side that slid on the rake face, w=1 the free side."""

    def __init__(self, E, h, L, R, contact=None, groove=False, step=4.0):
        self.E, self.h, self.hc, self.L = E, h, h * RATIO, L
        contact = h * 3.3 if contact is None else contact
        head = -math.pi / 2 + RAKE
        x, y = E[0] + LEFT[0] * self.hc / 2, E[1] + LEFT[1] * self.hc / 2
        self.c, self.n, self.step = [(x, y)], [LEFT], step
        s = 0.0
        while s < L:
            s += step
            if groove and s < contact:
                head += step * (.0016 if s < contact * .55 else -.0030)  # dips into the groove, meets the back wall
            elif s > contact:
                # the free end is the oldest, tightest part; the coil winds up like a clock spring
                r = math.sqrt(R * R + self.hc * 1.12 * max(0, L - s) / math.pi)
                head -= step / r
            x += math.cos(head) * step
            y += math.sin(head) * step
            self.c.append((x, y))
            self.n.append((math.sin(head), -math.cos(head)))

    def at(self, s, w):
        i = max(0.0, min(len(self.c) - 1.001, s / self.step))
        k, i = i - int(i), int(i)
        c = [lerp(self.c[i][j], self.c[i + 1][j], k) for j in (0, 1)]
        n = [lerp(self.n[i][j], self.n[i + 1][j], k) for j in (0, 1)]
        if s < 0:
            c = [c[j] + FLOW[j] * s for j in (0, 1)]
        return (c[0] + n[0] * (w - .5) * self.hc, c[1] + n[1] * (w - .5) * self.hc)

    def side(self, w, a=None, b=None):
        a = w * LAG * self.h if a is None else a
        b = self.L if b is None else b
        n = max(2, int((b - a) / 7))
        return [self.at(lerp(a, b, i / n), w) for i in range(n + 1)]

    def draw(self, pen, grid=0.0, travel=0.0, pitch=46.0):
        base = (self.E[0] - self.h / math.tan(PHI), self.E[1] - self.h)
        n = max(2, int(self.L / 40))
        for i in range(n):  # short pieces, so a closed coil stays readable
            a, b = self.L * i / n, self.L * (i + 1) / n
            f0 = LAG * self.h if i == 0 else a
            pen.poly(self.side(0, a, b) + self.side(1, max(f0, a), max(b, f0 + 1))[::-1], fill=METAL, outline=None)
            pen.poly(self.side(.06, a, b) + self.side(.26, max(a, f0 * .26), b)[::-1], fill=SHINE, outline=None)
            pen.poly(self.side(.8, max(a, f0), max(b, f0 + 1)) + self.side(1, max(a, f0), max(b, f0 + 1))[::-1],
                     fill=mix(METAL, DARK, .45), outline=None)
        # material lines that were vertical in the bar lean over once they are sheared
        lean = LAG * self.h + self.h / math.tan(PHI) / RATIO
        col = mix(METAL, INK, .35 + .4 * grid)
        s = (travel % pitch - pitch) / RATIO - lean
        while s < self.L:
            w0 = max(0.0, -s / (lean - LAG * self.h))
            w1 = min(1.0, (self.L - s) / lean)
            if w1 > w0:
                pen.line([self.at(s + lean * lerp(w0, w1, j / 6), lerp(w0, w1, j / 6)) for j in range(7)], col, 2.5, round_=False)
            s += pitch / RATIO
        if grid > 0:
            for w in (1 / 3, 2 / 3):
                pen.line(self.side(w), col, 2.5, round_=False)
        pen.line(self.side(0), INK, 4.5)
        pen.line(self.side(1), INK, 4.5)
        pen.line([self.at(self.L, 0), self.at(self.L, 1)], INK, 4.5)
        pen.line([self.E, base], INK, 3)
        return self


def rake_profile(E, scale=1.0):
    """Insert face with a formed chipbreaker: land, groove, back wall. (s along the face, depth into the insert)"""
    out = []
    for s, d in ((0, 0), (22, 3), (45, 16), (70, 30), (95, 36), (120, 27), (142, 2), (160, -20), (178, -27), (230, -27)):
        out.append((E[0] + FLOW[0] * s * scale - LEFT[0] * d * scale, E[1] + FLOW[1] * s * scale - LEFT[1] * d * scale))
    return out


def tool_body(pen, E, groove=False, scale=1.0):
    ex, ey = E
    q = lambda x, y: (ex + x * scale, ey + y * scale)
    pen.poly([q(150, -205), q(1500, -205), q(1500, -44), q(330, -30), q(230, -46)], fill=DARK, width=4)  # holder
    pen.line([q(330, -120), q(1500, -120)], mix(DARK, INK, .4), 3, round_=False)
    if groove:
        prof = rake_profile(E, scale)
        pen.poly(prof + [q(300, -226), q(262, -23)], fill=TOOL, width=5)
        pen.line(prof[:-1], GOLD, 6)
    else:
        top = (ex + FLOW[0] * 252 * scale, ey + FLOW[1] * 252 * scale)
        pen.poly([E, top, q(300, -228), q(262, -23)], fill=TOOL, width=5)
        pen.line([E, top], GOLD, 6)
    pen.circle(q(215, -128), 21 * scale, fill=BG, width=4)


def cutting(pen, sc, E=(1000, 800), h=62, R=70, L=600, grid=0.0, groove=False, move=True, tool=True, chip=True,
            contact=None, scale=1.0, speed=55.0, x0=-60, x1=1980):
    """Orthogonal cut in section. The bar runs off both sides of the frame."""
    ex, ey = E
    sx = ex - h / math.tan(PHI)
    base = 1090
    pen.poly([(x0, ey - h), (sx, ey - h), (ex, ey), (x1, ey), (x1, base), (x0, base)], fill=METAL, width=5)
    pen.line([(ex + 6, ey + 5), (x1, ey + 5)], SHINE, 6, round_=False)  # freshly cut face
    travel = sc.t * speed if move else 0
    x = x0 + (travel % 120)
    while x < x1:
        for k in range(2):
            pen.line([(x + k * 60, ey + 74 + k * 52), (x + k * 60 + 30, ey + 74 + k * 52)], mix(METAL, DARK, .8), 4, round_=False)
        x += 120
    pitch = 46.0
    if grid > 0:
        col = mix(METAL, INK, .75 * ease(grid))
        x = ex - 46 * 40 + travel % pitch
        while x < ex:
            top = ey - h if x < sx else ey - (ex - x) * math.tan(PHI)
            pen.line([(x, top), (x, ey)], col, 2.5, round_=False)
            x += pitch
        for w in (1 / 3, 2 / 3):
            pen.line([(x0, ey - h * w), (ex - h * w / math.tan(PHI), ey - h * w)], col, 2.5, round_=False)
        pen.dashed((x0, ey), (ex, ey), col, 2.5)
    if move:
        pen.arrow((ex - 620, ey + 100), (ex - 420, ey + 100), TEAL, 8)
    if tool:
        tool_body(pen, E, groove, scale)
    c = Chip(E, h, max(L, 12), R, contact, groove)
    if chip:
        c.draw(pen, ease(grid), travel, pitch)
    else:
        pen.line([(sx, ey - h), E], INK, 4)
    pen.circle(E, 6, fill=RED, outline=None)
    return (sx, ey - h), c


def bridge(pen, sc, u):
    y0, y1 = 760, 545
    # a train rolls over the deck
    tx = lerp(-250, 1010, ease(sc.t / 3.2))
    for k in range(3):
        x = tx - k * 165
        pen.rect((x, y0 - 92, x + 150, y0 - 34), fill=(TEAL if k == 0 else TOOL), radius=8, width=4)
        if k == 0:
            pen.rect((x + 100, y0 - 128, x + 122, y0 - 92), fill=TEAL, width=4)
            pen.rect((x + 4, y0 - 124, x + 56, y0 - 90), fill=TEAL, width=4)
        for wx in (x + 34, x + 116):
            pen.circle((wx, y0 - 26), 15, fill=DARK, width=4)
    pen.rect((-300, 200, 58, 960), fill=BG, outline=None)
    pen.rect((1072, 200, 2000, 960), fill=BG, outline=None)
    xs = [150 + i * 137 for i in range(7)]
    bars = [[(60, y0), (1070, y0)], [(xs[0] + 68, y1), (xs[-1] - 68, y1)]]
    for i in range(6):
        bars.append([(xs[i], y0), ((xs[i] + xs[i + 1]) / 2, y1)])
        bars.append([((xs[i] + xs[i + 1]) / 2, y1), (xs[i + 1], y0)])
    for x in (190, 930):
        pen.poly([(x - 62, 910), (x - 34, y0 + 14), (x + 34, y0 + 14), (x + 62, 910)], fill=DARK, width=4)
    for i, b in enumerate(bars):
        v = max(0, min(1, u * 9 - i * .6))
        if v > 0:
            q = part(b, v)
            pen.line(q, INK, 24)
            pen.line(q, METAL, 16)
    for i, x in enumerate(xs):
        if u > .4 + i * .07:
            pen.circle((x, y0), 13, fill=SHINE, width=4)


def view(im, sc, a, b, z0, z1, focus, at=(960, 690)):
    """Camera move between two moments."""
    k = ease((sc.t - a) / max(.1, b - a))
    return Pen(im, lerp(z0, z1, k), focus, at)


def s0(sc, im):
    if sc.t < sc.at(1):
        pen = Pen(im)
        bridge(pen, sc, min(1, .3 + sc.t / 1.6))
        pen.tag((565, 480), 'STEEL', sc.u(0, .25), RED, 40)
        pen.tag((565, 955), 'STRONG ENOUGH TO CARRY A TRAIN', sc.u(0, .5), TEAL, 28)
        archive(pen, sc, 'lathe_a', (1160, 330, 1830, 833), sc.u(0, .4), sc.at(0, .4))
        return
    if sc.t < sc.at(2):
        E = (1000, 800)
        pen = view(im, sc, sc.at(1), sc.at(2), 1.0, 1.12, E, (1000, 900))
        cutting(pen, sc, E, L=90 + 1650 * sc.u(1, .02, 4.0))
        pen.leader((1600, 480), (1190, 660), 'CUTTING TOOL', sc.u(1, .1), INK, 32)
        pen.leader((250, 560), (420, 770), 'STEEL BAR', sc.u(1, .3), TEAL, 32)
        pen.tag((330, 330), 'CURLS LIKE PAPER', sc.u(1, .66), RED, 38)
        return
    pen = Pen(im)
    pen.line([(960, 270), (960, 800)], MUT, 2, round_=False)
    pen.tag((480, 310), 'SNAP OFF?', sc.u(2, 0, .5), RED, 38)
    pen.rect((-20, 560, 360, 690), fill=METAL, width=5)
    for i in range(8):
        v = (sc.t - sc.at(2, .05) - i * .2) / 1.1
        if v > 0:
            x, y = 370 + (90 + i * 47) * min(v, 1.3), 580 - 330 * v + 520 * v * v
            y = min(y, 800 + (i % 3) * 16)
            a = i * 1.3 + min(v, 1) * 4
            pen.poly([(x + r * math.cos(a + q), y + r * math.sin(a + q)) for r, q in ((38, 0), (30, 1.4), (40, 2.6), (28, 4.2))], fill=METAL, width=4)
    pen.tag((1440, 310), 'OR CURL?', sc.u(2, .3, .5), TEAL, 38)
    ribbon(pen, spiral((1440, 600), 30, 215, 2.6, start=0, sign=-1, n=300), 46, sc.u(2, .25, 2.0))
    v = sc.u(2, .68, .4)
    if v > 0:
        pen.text((960, 905), 'Why?', 'serifb', int(60 + 60 * ease(v)), RED)


def s1(sc, im):
    E = (1000, 800)
    if sc.t < sc.at(1):
        pen = view(im, sc, sc.at(0, .1), sc.at(1), 1.15, 2.6, E, (960, 740))
        cutting(pen, sc, E, L=620)
        pen.circle(E, lerp(170, 34, sc.u(0, .1, 1.5)), outline=RED, width=4)
        pen.leader((1500, 930), E, 'CUTTING EDGE', sc.u(0, .3), RED, 36)
        return
    if sc.t < sc.at(2):
        pen = Pen(im, 1.7, E, (960, 760))
        cutting(pen, sc, E, chip=False)
        for i in range(16):
            v = ((sc.t - sc.at(1) + i * .11) % 1.3) / 1.3
            x, y = 960 - 150 * v - (i % 5) * 22, 745 - 230 * v + 260 * v * v - (i % 4) * 16
            pen.poly([(x, y), (x + 20, y - 7), (x + 15, y + 15), (x + 2, y + 13)], fill=METAL, width=2.5)
        pen.cross((890, 690), 80, sc.u(1, .3, .7), width=11)
        pen.tag((960, 320), 'IT DOES NOT CRUMBLE', sc.u(1, .3), RED, 42)
        return
    if sc.t < sc.at(2, .52):
        pen = view(im, sc, sc.at(2), sc.at(2, .35), 1.7, 3.1, (975, 770), (900, 690))
        cutting(pen, sc, E, L=900, grid=sc.u(2, 0, .8))
        S = (E[0] - 62 / math.tan(PHI), E[1] - 62)
        v = sc.u(2, .14, .7)
        if v > 0:
            pen.line(part([S, E], v), RED + (110,), 15 + 3 * math.sin(sc.t * 7))
            pen.line(part([S, E], v), RED, 4)
        pen.leader((420, 380), ((S[0] + E[0]) / 2, (S[1] + E[1]) / 2), 'SHEAR ZONE', sc.u(2, .16), RED, 40)
        pen.leader((420, 940), (870, 770), 'SQUARES IN', sc.u(2, .26), INK, 30)
        pen.leader((1500, 330), (1010, 690), 'SLANTED OUT', sc.u(2, .34), INK, 30)
        return
    pen = view(im, sc, sc.at(2, .52), sc.at(2, .72), 2.6, 1.12, E, (1000, 900))
    cutting(pen, sc, E, L=900 + 900 * sc.u(2, .55, 3.2), grid=1)
    for k in range(3):
        o = 36 + k * 62
        a = (E[0] + FLOW[0] * o + 24, E[1] + FLOW[1] * o + 6)
        pen.arrow(a, (a[0] + FLOW[0] * 50, a[1] + FLOW[1] * 50), RED, 7, sc.u(2, .58 + k * .04, .4), 18)
    pen.leader((1560, 420), (E[0] + FLOW[0] * 225, E[1] + FLOW[1] * 225), 'RAKE FACE', sc.u(2, .62), RED, 36)
    pen.tag((310, 330), 'ONE CONTINUOUS CHIP', sc.u(2, .78), TEAL, 36)


def lathe(pen, sc, x, y, r, x1, tool_x):
    """Side view: chuck, bar and tool; stripes show rotation."""
    pen.rect((x, y - r, x1, y + r), fill=METAL, width=5)
    pen.rect((x, y - r + 12, x1 - 30, y - r + 34), fill=SHINE, outline=None)
    pen.ellipse((x1 - 50, y - r, x1 + 50, y + r), fill=PALE, width=5)
    for j in range(8):
        a = (sc.t * 3 + j * math.tau / 8) % math.tau
        if math.cos(a) > 0:
            yy = y + (r - 4) * math.sin(a)
            pen.line([(x, yy), (x1 - 46 * math.cos(a) * 0 - 50 * math.sqrt(max(0, 1 - math.sin(a) ** 2)), yy)], mix(METAL, DARK, .75 * math.cos(a)), 3, round_=False)
    pen.rect((x - 190, y - r - 70, x, y + r + 70), fill=DARK, radius=16, width=5)
    for j in range(3):
        a = (sc.t * 3 + j * math.tau / 3) % math.tau
        if math.cos(a) > -.2:
            yy = y + (r + 20) * math.sin(a)
            pen.rect((x - 70, yy - 34, x + 46, yy + 34), fill=PALE, radius=6, width=4)


def lathe_tool(pen, x, y):
    pen.poly([(x, y), (x + 60, y + 24), (x + 74, y + 96), (x + 6, y + 96)], fill=TOOL, width=5)
    pen.rect((x - 6, y + 92, x + 92, y + 420), fill=DARK, width=5)


def s2(sc, im):
    E = (1000, 800)
    if sc.t < sc.at(1):
        pen = Pen(im, 1.18, E, (1000, 900))
        _, c = cutting(pen, sc, E, L=350 + 900 * sc.u(0, 0, 2.2))
        v = sc.u(0, .4, .8)
        if v > 0:
            loop = c.c[int(len(c.c) * .45):]
            m0 = (sum(p[0] for p in loop) / len(loop), sum(p[1] for p in loop) / len(loop))
            i = int(len(c.c) * .55)
            pen.circle(m0, 9, fill=RED, outline=None)
            pen.arrow(m0, c.at(i * 4, 0), RED, 6, v, 22)
            pen.tag((330, 330), 'IT CURVES AS IT FORMS', sc.u(0, .45), RED, 36)
        return
    if sc.t < sc.at(2):
        pen = Pen(im, 1.18, E, (1000, 900))
        R = 70 + 34 * math.sin((sc.t - sc.at(1)) * 1.3)
        cutting(pen, sc, E, L=1250, R=max(40, R))
        glow = sc.u(1, .12, .6)
        for k in range(4):
            r = (16 + k * 15 + 4 * math.sin(sc.t * 5 + k)) * glow
            pen.circle((E[0] - 10, E[1] - 26), r, outline=(RED if k < 2 else GOLD) + (200,), width=5)
        for k, (word, xy, to, col) in enumerate((('STRESS', (300, 400), (962, 776), INK), ('HEAT', (300, 560), (990, 775), RED),
                                                 ('MATERIAL', (300, 700), (640, 830), TEAL), ('TOOL GEOMETRY', (1580, 420), (1100, 590), INK))):
            pen.leader(xy, to, word, sc.u(1, .02 + k * .2), col, 36)
        return
    if sc.t < sc.at(2, .55):
        pen = view(im, sc, sc.at(2), sc.at(2, .55), 1.0, 1.08, (700, 650), (700, 650))
        y, r = 620, 165
        u = sc.u(2, 0, 2.6)
        # a loose helix: the half behind the bar is hidden by it
        wrap = []
        for i in range(620):
            q = i / 620
            a = q * 6.4 * math.tau + math.pi / 2
            rad = r + 26 + 26 * math.sin(q * 17) + 34 * q
            wrap.append((1010 - 560 * q + 30 * math.sin(q * 23), y + rad * math.sin(a), math.cos(a)))
        shown = wrap[:max(3, int(len(wrap) * u))]

        def runs(front):
            cur = []
            for p in shown:
                if (p[2] >= 0) == front:
                    cur.append(p[:2])
                elif cur:
                    yield cur
                    cur = []
            if cur:
                yield cur
        for q in runs(False):
            ribbon(pen, q, 24, face=mix(METAL, DARK, .5), shine=METAL, ends=False)
        lathe(pen, sc, 260, y, r, 1210, 1000)
        lathe_tool(pen, 1000, y + r - 10)
        for q in runs(True):
            ribbon(pen, q, 24, ends=False)
        pen.tag((640, 955), 'A LONG RIBBON WRAPS THE WORK', sc.u(2, .16), RED, 34)
        archive(Pen(im), sc, 'chips', (1330, 330, 1850, 720), sc.u(2, .22), sc.at(2, .22))
        return
    # close to the turned surface
    pen = Pen(im)
    pen.rect((-40, 560, 1980, 1100), fill=METAL, width=6)
    for i in range(64):  # regular feed marks
        x = i * 32 - 10
        pen.arc((x + 16, 520), 62, 58, 122, mix(METAL, DARK, .6), 3)
        pen.line([(x, 580), (x, 1000)], mix(METAL, SHINE, .8), 5, round_=False)
    tip = lerp(120, 1640, ease((sc.t - sc.at(2, .55)) / 3.0))
    for k in range(4):
        pts = [(x, 655 + k * 78 + 26 * math.sin(x / 95 + k * 1.7)) for x in range(-20, int(tip) - k * 60, 14)]
        if len(pts) > 2:
            pen.line(pts, INK, 9)
            pen.line(pts, RED, 5)
    ribbon(pen, coil([(tip - 760, 470), (tip - 300, 480), (tip, 530)], 78, 92, -sc.t * 6), 22)
    pen.tag((420, 310), 'FRESH SURFACE', sc.u(2, .57), TEAL, 36)
    pen.tag((1330, 310), 'SCRATCHED BY ITS OWN CHIP', sc.u(2, .72), RED, 36)


GK = dict(h=40, R=34, contact=150, groove=True)


def s3(sc, im):
    E = (1000, 800)
    if sc.t < sc.at(1):
        pen = Pen(im)
        # the insert from above
        q = lambda k: [(560 + k * x, 640 + k * y) for x, y in ((0, -350), (330, 0), (0, 330), (-330, 0))]
        pen.poly(q(1), fill=TOOL, width=6)
        pen.poly(q(.86), fill=mix(TOOL, DARK, .45), width=3)
        pen.poly(q(.68), fill=TOOL, width=3)
        pen.circle((560, 635), 74, fill=BG, width=5)
        pen.circle((560, 635), 92, fill=None, width=3)
        pen.leader((210, 330), (450, 405), 'CUTTING EDGE', sc.u(0, .1), RED, 34)
        pen.leader((210, 940), (400, 745), 'GROOVE', sc.u(0, .36), TEAL, 34)
        v = sc.u(0, .5, .8)
        if v > 0:
            c, r = (1400, 620), 330 * ease(v)
            pen.line([(745, 395), (c[0] - r * .7, c[1] - r * .71)], INK, 3)
            pen.line([(745, 555), (c[0] - r * .7, c[1] + r * .71)], INK, 3)
            pen.circle((705, 475), 88, outline=INK, width=5)
            pen.circle(c, r, fill=WHITE, width=6)
            if v >= 1:
                prof = [(1150, 562), (1200, 600), (1260, 640), (1325, 640), (1385, 590), (1430, 520), (1480, 500), (c[0] + 304, 500)]
                rim = [(c[0] + 326 * math.cos(math.radians(q)), c[1] + 326 * math.sin(math.radians(q))) for q in range(-21, 134, 3)]
                pen.poly(prof + rim, fill=TOOL, width=4)
                pen.line(part(prof[:7], sc.u(0, .72, .8)), RED, 11)
                pen.tag((1420, 780), 'CUT THROUGH', sc.u(0, .76), INK, 30)
        return
    if sc.t < sc.at(2):
        pen = view(im, sc, sc.at(1), sc.at(2), 1.45, 1.65, (1020, 720), (1000, 740))
        _, c = cutting(pen, sc, E, L=60 + 700 * sc.u(1, 0, 2.4), **GK)
        v = sc.u(1, .45, 1.0)
        if v > 0:
            g = Chip(E, 40, 900, 110, 150).side(.5)
            for i in range(0, int(len(g) * ease(v)) - 2, 5):
                pen.line(g[i:i + 3], RED, 5, round_=False)
        pen.leader((1560, 420), rake_profile(E)[6], 'CHIP BREAKER', sc.u(1, .1), RED, 38)
        pen.tag((240, 330), 'NO GROOVE: WIDE', sc.u(1, .5), RED, 30)
        pen.tag((240, 420), 'GROOVE: TIGHT', sc.u(1, .7), TEAL, 30)
        return
    if sc.t < sc.at(3):
        pen = Pen(im, 1.7, E, (780, 850))
        t0, period = sc.at(2), 1.25
        cyc = (sc.t - t0) % period / period
        n = int((sc.t - t0) / period)
        cutting(pen, sc, E, L=170 + 420 * cyc, **GK)
        flat = Pen(im)
        for k in range(n):
            age = sc.t - t0 - (k + 1) * period
            v = min(1, age / .8)
            v = age / 1.0
            x, y = 650 - 760 * v, 480 - 420 * v + 560 * v * v
            ribbon(flat, spiral((x, y), 52, 60, .78, start=2.6 - v * 6, n=60), 46)
            if age < .3:
                for a in range(0, 360, 45):
                    w = math.radians(a)
                    flat.line([(700 + 60 * math.cos(w), 520 + 60 * math.sin(w)), (700 + 115 * math.cos(w), 520 + 115 * math.sin(w))], RED, 8)
        flat.tag((1480, 330), 'IT BREAKS', sc.u(2, .32), RED, 48)
        flat.tag((1480, 420), 'WITH THE RIGHT CUTTING CONDITIONS', sc.u(2, .5), INK, 26)
        return
    if sc.t < sc.at(4):
        archive(Pen(im), sc, 'lathe_b', (420, 262, 1500, 880), 1, sc.at(3))
        return
    pen = Pen(im)
    pen.line([(960, 270), (960, 880)], MUT, 2, round_=False)
    pen.tag((480, 310), 'NO CONTROL', sc.u(4, 0, .4), RED, 38)
    pen.tag((1440, 310), 'CONTROLLED', sc.u(4, .28, .4), TEAL, 38)
    path = [(480 + (300 - 20 * j * .3) * math.cos(j * .62) * (1 - .035 * j), 620 + 190 * math.sin(j * .97 + .5) * (1 - .02 * j)) for j in range(15)]
    ribbon(pen, coil(path, 62, 74, sc.t), 19, sc.u(4, 0, 2.0))
    for j in range(12):
        v = ease((sc.t - sc.at(4, .3) - j * .09) / .45)
        if v > 0:
            x, y = 1170 + (j % 4) * 180, 460 + (j // 4) * 155
            ribbon(pen, spiral((x, lerp(y - 110, y, v)), 40, 48, .78, start=.6 + j * .5, n=50), 36)
    pen.tag((960, 940), 'THE TOOL SHAPES ITS OWN WASTE', sc.u(4, .55), INK, 34)


def s4(sc, im):
    E = (1000, 800)
    h = 62
    sx = E[0] - h / math.tan(PHI)
    if sc.t < sc.at(2):
        first = sc.t < sc.at(1)
        pen = view(im, sc, 0, sc.at(1), 1.5, 2.3, (900, 770), (900, 680)) if first else \
            view(im, sc, sc.at(1), sc.at(1, .5), 2.3, 2.9, (900, 770), (900, 680)) if sc.t < sc.at(1, .5) else \
            Pen(im, 2.9, (900, 770), (900, 680))
        # one block of the layer, marked in gold, followed through the shear plane
        front = lerp(700, 830, ease(sc.t / sc.at(1))) if first else lerp(830, 1230, (sc.t - sc.at(1)) / (sc.at(2) - sc.at(1)))
        back = front - 150
        _, c = cutting(pen, sc, E, L=900, grid=.55, speed=0)
        v = sc.u(0, .1, .6)
        gold = GOLD + (int(225 * v),)
        # part still in the bar
        a, b = back, min(front, E[0])
        if b > a:
            top_b = min(b, sx)
            poly = [(a, E[1] - h if a < sx else E[1] - (E[0] - a) * math.tan(PHI))]
            if a < sx:
                poly.append((top_b, E[1] - h))
            if b > sx:
                poly.append((b, E[1] - (E[0] - b) * math.tan(PHI)))
            poly += [(b, E[1]), (a, E[1])]
            pen.poly(poly, fill=gold, width=3)
        # part already sheared: same material lines, leaning over
        lean = LAG * h + h / math.tan(PHI) / RATIO

        def edge(x):
            s = (x - E[0]) / RATIO
            w0 = max(0.0, -s / (lean - LAG * h))
            return [c.at(s + lean * lerp(w0, 1, j / 8), lerp(w0, 1, j / 8)) for j in range(9)] if w0 < 1 else None
        fe, be = edge(front), edge(back)
        if fe:
            if be:
                pen.poly(be + c.side(1, (back - E[0]) / RATIO + lean, (front - E[0]) / RATIO + lean) + fe[::-1], fill=gold, width=3)
            else:
                pen.poly([c.at(LAG * h * j / 8, j / 8) for j in range(int(8 * max(0, -(front - E[0]) / RATIO / (lean - LAG * h))), 9)]
                         + c.side(1, LAG * h, (front - E[0]) / RATIO + lean) + fe[::-1], fill=gold, width=3)
        pen.circle(E, 6, fill=RED, outline=None)
        if first:
            pen.leader((380, 380), (front - 75, E[1] - h / 2), 'WATCH THIS BLOCK', sc.u(0, .2), RED, 38)
        else:
            pen.line([(sx, E[1] - h), E], RED, 6)
            pen.leader((380, 380), ((sx + E[0]) / 2, E[1] - h / 2), 'SHEAR ZONE', sc.u(1, .12), RED, 38)
            pen.tag((1480, 330), 'IT CHANGES SHAPE', sc.u(1, .6), INK, 34)
        return
    pen = Pen(im)
    pen.line([(960, 262), (960, 880)], MUT, 2, round_=False)
    pen.tag((480, 310), 'BEFORE THE CUT', sc.u(2, 0, .4), INK, 38)
    pen.tag((1440, 310), 'AFTER THE CUT', sc.u(2, .25, .4), TEAL, 38)
    # both blocks have the same area: 12 cells, 1.6 times thicker and 1.6 times shorter on the right
    k = 1.6
    cw, ch, y = 118, 62, 600
    gold = sc.u(3, .02, .8)

    def block(x, cw, ch, v, lean=0.0):
        for c in range(6):
            for r in range(2):
                a = max(0, min(1, v * 7 - c))
                if a > 0:
                    x0, y0 = x + c * cw, y - ch + r * ch
                    f = lambda yy: lean * (y - yy)
                    pen.poly([(x0 + f(y0), y0), (x0 + cw * a + f(y0), y0), (x0 + cw * a + f(y0 + ch), y0 + ch), (x0 + f(y0 + ch), y0 + ch)],
                             fill=mix(METAL, GOLD, ease(gold * 2 - (c * 2 + r) / 12)), width=4)
                    if gold > (c * 2 + r) / 14:
                        pen.text((x0 + cw * a / 2 + f(y0 + ch / 2), y0 + ch / 2), str(c * 2 + r + 1), 'bold', 26)

    grow = ease(sc.u(2, .28, 1.3))
    bx, ax = 145, 1440 - 3 * cw / k
    block(bx, cw, ch, sc.u(2, .02, .8))
    if sc.t > sc.at(2, .28):
        w, hh = lerp(cw, cw / k, grow), lerp(ch, ch * k, grow)
        block(1440 - 3 * w, w, hh, 2, .32 * grow)

    def dim(p, q, word, xy, v, color):
        if v > 0:
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            pen.arrow(m, p, color, 6, v, 20)
            pen.arrow(m, q, color, 6, v, 20)
            pen.tag(xy, word, v, color, 32)

    # the same height guides carry the old thickness across to the new block
    g = sc.u(2, .5, .8)
    if g > 0:
        for yy in (y - ch, y + ch):
            pen.dashed((bx + 6 * cw, yy), (lerp(bx + 6 * cw, 1790, ease(g)), yy), RED, 3)
    dim((95, y - ch), (95, y + ch), 'THIN', (110, y - ch - 60), sc.u(2, .1), RED)
    dim((1800, y - ch * k), (1800, y + ch * k), 'THICKER', (1780, y - ch * k - 60), sc.u(2, .58), RED)
    dim((bx, 790), (bx + 6 * cw, 790), 'LONG', (bx + 3 * cw, 850), sc.u(2, .16), TEAL)
    dim((ax, 790), (ax + 6 * cw / k, 790), 'SHORTER', (1440, 850), sc.u(2, .74), TEAL)
    pen.tag((960, 940), 'SAME 12 CELLS: DEFORMED, NOT EXPANDED', sc.u(3, .35), INK, 36)


def s5(sc, im):
    pen = Pen(im)
    if sc.t < sc.at(2):
        pen.line([(960, 262), (960, 880)], MUT, 2, round_=False)
        bend = ease((sc.t - sc.at(1, .05)) / 2.4)
        tight = sc.u(1, .5, 1.2)
        for x, r, label, color in ((480, 250, 'WIDE BEND', TEAL), (1440, 105, 'TIGHT BEND', RED)):
            length, pts, head, px, py = 520, [], math.pi, 0.0, 0.0
            for i in range(121):
                pts.append((px, py))
                head += bend / r * length / 120
                px += math.cos(head) * length / 120
                py += math.sin(head) * length / 120
            mx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
            my = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
            pts = [(x + p[0] - mx, 580 + p[1] - my) for p in pts]
            # tension on the outside of the bend, in proportion to thickness over radius
            heat = min(1, 105 / r) * bend
            nn = normals(pts)
            ribbon(pen, pts, 74, sc.u(0, 0, 1.2) if sc.t < sc.at(1) else 1)
            if bend > .05:
                sgn = 1 if sum((p[0] - x) * n[0] + (p[1] - 580) * n[1] for p, n in zip(pts, nn)) > 0 else -1
                out = [(p[0] + sgn * n[0] * 31, p[1] + sgn * n[1] * 31) for p, n in zip(pts, nn)]
                pen.line(out, mix(SHINE, RED, heat), 11, round_=False)
                if tight > 0:
                    step = 24 if r < 200 else 40
                    for i in range(6, 118, 12):
                        ln = (step if r < 200 else 10) * ease(tight) * 1.6
                        q = (pts[i][0] + sgn * nn[i][0] * 48, pts[i][1] + sgn * nn[i][1] * 48)
                        pen.arrow(q, (q[0] + sgn * nn[i][0] * ln, q[1] + sgn * nn[i][1] * ln), color, 5, 1, 13)
            pen.tag((x, 310), label, sc.u(1, .1) if r > 200 else sc.u(1, .42), color, 38)
        pen.tag((480, 860), 'CHIP STAYS IN ONE PIECE', sc.u(1, .2), TEAL, 30)
        for i, (x, val, color) in enumerate(((210, .28, TEAL), (1170, .85, RED))):
            v = sc.u(1, .62 + i * .06, 1.0)
            if v > 0:
                pen.rect((x + 130, 925, x + 540, 957), fill=WHITE, width=3)
                pen.rect((x + 133, 928, x + 133 + 404 * val * ease(v), 954), fill=color, outline=None)
                pen.text((x + 110, 941), 'STRAIN', 'bold', 26, INK, 'rm')
        return
    if sc.t < sc.at(3):
        u = (sc.t - sc.at(2)) / (sc.at(3) - sc.at(2))
        pen = view(im, sc, sc.at(2), sc.at(2, .5), 1.0, 1.15, (860, 660), (700, 640))
        c, r = (860, 660), 250
        broke = sc.u(2, .6, .8)
        aa = lambda a0, a1, off=(0, 0): [(c[0] + off[0] + r * math.cos(math.radians(lerp(a0, a1, i / 90))),
                                          c[1] + off[1] + r * math.sin(math.radians(lerp(a0, a1, i / 90)))) for i in range(91)]
        cut_a = 292
        if broke <= 0:
            ribbon(pen, aa(150, 420), 120, ends=True)
        else:
            d = ease(broke) * 95
            ribbon(pen, aa(150, cut_a - 1, (-d * .35, 0)), 120)
            ribbon(pen, aa(cut_a + 1, 420, (d, d * .25)), 120)
        crack = sc.u(2, .2, 1.8)
        if broke <= 0:
            if crack > 0:
                zig = []
                for i in range(10):
                    rr = r + 62 - 118 * i / 9 * ease(crack)
                    q = math.radians(cut_a + (1.6 if i % 2 else -1.6))
                    zig.append((c[0] + rr * math.cos(q), c[1] + rr * math.sin(q)))
                w = math.radians(4.5 * ease(crack))
                a0 = math.radians(cut_a)
                pen.poly([(c[0] + (r + 64) * math.cos(a0 - w), c[1] + (r + 64) * math.sin(a0 - w)), zig[-1],
                          (c[0] + (r + 64) * math.cos(a0 + w), c[1] + (r + 64) * math.sin(a0 + w))], fill=BG, outline=None)
                pen.line(zig, RED, 7)
            for sgn in (-1, 1):  # pulling the outside apart
                p0, p1 = math.radians(cut_a + sgn * 12), math.radians(cut_a + sgn * 34)
                rr = r + 92
                pen.arrow((c[0] + rr * math.cos(p0), c[1] + rr * math.sin(p0)), (c[0] + rr * math.cos(p1), c[1] + rr * math.sin(p1)), RED, 9, sc.u(2, .05, .6), 26)
        a0 = math.radians(cut_a)
        pen.leader((1560, 330), (c[0] + (r + 50) * math.cos(a0 + .35), c[1] + (r + 50) * math.sin(a0 + .35)), 'OUTSIDE IS STRETCHED', sc.u(2, .06), RED, 34)
        pen.tag((1560, 560), 'CRACK', sc.u(2, .32), RED, 38)
        pen.tag((1560, 760), 'IT MAY FRACTURE', sc.u(2, .62), RED, 42)
        return
    if sc.t < sc.at(3, .45):
        pen = Pen(im, 1.9, (1020, 720), (930, 670))
        _, c = cutting(pen, sc, (1000, 800), L=640, **GK)
        q = part(c.side(.5), sc.u(3, .02, 1.0))
        pen.line(q, RED, 9)
        pen.leader((1560, 420), rake_profile((1000, 800))[6], 'GEOMETRY GUIDES THE PATH', sc.u(3, .06), RED, 32)
        return
    archive(pen, sc, 'chips_b', (420, 262, 1500, 880), 1, sc.at(3, .45))


def draw(i, sc, im):
    (s0, s1, s2, s3, s4, s5)[i](sc, im)


if __name__ == '__main__':
    for a in PICKS.values():  # decode the film clips once, before the workers start
        film_frames(str(ARCH / a['file']))
    render('114', 'THE CUTTING EDGE', HEADS, draw, HERE / 'out' / '114.mp4')
