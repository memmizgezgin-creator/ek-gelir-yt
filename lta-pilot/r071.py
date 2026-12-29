# Pilot 071, the atmospheric railway: side view, pipe cross-section, pumping house and the leather valve.
import json, math
from PIL import Image, ImageOps
from kit import *

ARCH = HERE / 'archive'
PICKS = json.loads((ARCH / 'picks.json').read_text())['071']
GROUND = (178, 164, 138); SKY = (228, 226, 214); BRICK = (170, 112, 86); WOOD = (150, 112, 74)

HEADS = [
    ('The train with no engine', 'Britain and Ireland in the 1840s.'),
    ('Pumped ahead, pushed from behind', 'The atmosphere does the pushing.'),
    ('One arm through one slot', 'The pipe in cross-section.'),
    ('The leather valve', 'Open for the arm, shut again behind it.'),
    ('The weak point', 'South Devon Railway, 1847 to 1848.'),
    ('A strip of leather', 'What ended the experiment in Devon.'),
]


def archive(pen, sc, key, box, t0, u=None):
    a = PICKS[key]
    size = (int(box[2] - box[0]), int(box[3] - box[1]))
    age = max(0.0, sc.t - t0)
    src = load(str(ARCH / a['file']))
    if a.get('fit'):  # engravings and drawings are shown whole, never cropped
        im = ImageOps.contain(src, (size[0] * SS, size[1] * SS), Image.LANCZOS)
        img = Image.new('RGB', (size[0] * SS, size[1] * SS), WHITE)
        k = 1 - .05 * min(1, age / 6)
        img.paste(im, ((img.width - im.width) // 2, (img.height - im.height) // 2))
        mx, my = int(img.width * (1 - k) / 2), int(img.height * (1 - k) / 2)
        img = img.resize(img.size, Image.BICUBIC, box=(mx * .4, my * .4, img.width - mx * .4, img.height - my * .4))
    else:
        img = kenburns(src, size, min(1, age / 7), 1.0, 1.14, a.get('focus', (.5, .5)))
    card(pen, box, img, a['caption'], a['credit'], sc.u_t(t0) if u is None else u)


Scene.u_t = lambda self, t0, over=.8: max(0.0, min(1.0, (self.t - t0) / over))


def wheel(pen, x, y, r, a):
    pen.circle((x, y), r, fill=DARK, width=4)
    pen.circle((x, y), r * .28, fill=INK, outline=None)
    for k in range(4):
        q = a + k * math.pi / 4
        pen.line([(x - r * .8 * math.cos(q), y - r * .8 * math.sin(q)), (x + r * .8 * math.cos(q), y + r * .8 * math.sin(q))], PALE, 2.5, round_=False)


def carriage(pen, x, y, dist, scale=1.0, label=True):
    """Open-sided early carriage; y is the rail head."""
    s = scale
    pen.rect((x - 190 * s, y - 190 * s, x + 190 * s, y - 55 * s), fill=TOOL, radius=18 * s, width=4)
    pen.rect((x - 205 * s, y - 208 * s, x + 205 * s, y - 188 * s), fill=DARK, radius=8 * s, width=3)
    for k in range(3):
        wx = x - 165 * s + k * 118 * s
        pen.rect((wx, y - 168 * s, wx + 94 * s, y - 108 * s), fill=SKY, radius=8 * s, width=3)
    pen.rect((x - 200 * s, y - 62 * s, x + 200 * s, y - 45 * s), fill=INK, outline=None)
    for wx in (x - 120 * s, x + 120 * s):
        wheel(pen, wx, y - 34 * s, 34 * s, dist / (34 * s))


def track(pen, y=820, x0=60, x1=1860, shift=0.0):
    pen.rect((x0, y, x1, y + 14), fill=INK, outline=None)
    x = x0 - (shift % 80)
    while x < x1:
        if x > x0 - 10:
            pen.rect((x, y + 16, x + 34, y + 36), fill=WOOD, width=2)
        x += 80


def pipe_side(pen, y=838, x0=60, x1=1860):
    pen.rect((x0, y, x1, y + 66), fill=DARK, radius=12, width=4)
    pen.rect((x0 + 8, y - 6, x1 - 8, y + 6), fill=LEATHER, width=2)
    x = x0 + 130
    while x < x1:
        pen.rect((x, y - 2, x + 14, y + 70), fill=INK, outline=None)
        x += 230


def locomotive(pen, x, y, color=MUT):
    pen.rect((x - 150, y - 150, x + 70, y - 60), fill=None, outline=color, width=6, radius=40)
    pen.rect((x + 70, y - 200, x + 170, y - 60), fill=None, outline=color, width=6)
    pen.rect((x - 120, y - 215, x - 80, y - 150), fill=None, outline=color, width=6)
    for k, r in ((-110, 34), (-20, 34), (100, 48)):
        pen.circle((x + k, y - r), r, outline=color, width=6)


def s0(sc, im):
    if sc.t < sc.at(0, .5):
        pen = Pen(im)
        x = lerp(430, 1060, sc.t / sc.at(0, .5))
        track(pen)
        carriage(pen, x, 820, x)
        pen.tag((960, 330), '1840s', sc.u(0, .05), RED, 60, box=False)
        locomotive(pen, x + 420, 820)
        pen.cross((x + 420, 700), 130, sc.u(0, .55, .7))
        pen.tag((x + 420, 500), 'NO LOCOMOTIVE', sc.u(0, .65), RED, 34)
        return
    if sc.t < sc.at(1):
        archive(Pen(im), sc, 'open', (420, 265, 1500, 880), sc.at(0, .5))
        return
    if sc.t < sc.at(2):
        pen = Pen(im, lerp(1.0, 1.18, ease((sc.t - sc.at(1)) / 2.6)), (960, 800), (960, 720))
        x = 500 + 90 * (sc.t - sc.at(1))
        pipe_side(pen)
        track(pen)
        carriage(pen, x, 820, x)
        pen.leader((1400, 640), (1230, 850), 'PIPE BETWEEN THE RAILS', sc.u(1, .1), RED, 32)
        for k in range(5):
            v = sc.u(1, .5 + k * .07, .5)
            xx = 180 + k * 70 + (sc.t * 160) % 70
            pen.arrow((xx, 871), (xx + 55, 871), WHITE, 7, v, 18)
        pen.tag((330, 640), 'AIR DOES THE WORK', sc.u(1, .55), TEAL, 32)
        return
    # third sentence: a simple map of the first line
    pen = Pen(im)
    u = sc.u(2, 0, 1.6)
    coast = [(1180, 270), (1080, 390), (1150, 470), (1050, 560), (1130, 650), (1270, 720), (1330, 850), (1270, 990)]
    pen.poly(coast + [(1860, 990), (1860, 270)], fill=(184, 205, 204), outline=None)
    pen.line(part(coast, u), INK, 5)
    pen.text((1560, 420), 'IRISH SEA', 'serif', 40, TEAL)
    route = [(520, 330), (660, 470), (800, 590), (930, 720), (1060, 820), (1200, 850)]
    pen.line(part(route[:5], sc.u(2, .08, 1.0)), INK, 9)
    pen.line(part(route[3:], sc.u(2, .5, 1.2)), RED, 17)
    for (x, y), name, v, lx in (((520, 330), 'DUBLIN', sc.u(2, .1), -120), ((930, 720), 'KINGSTOWN', sc.u(2, .35), -170),
                                ((1200, 850), 'DALKEY', sc.u(2, .65), 0)):
        if v > 0:
            pen.circle((x, y), 17, fill=WHITE, width=6)
            pen.tag((x + lx, y + (62 if name == 'DALKEY' else 0)), name, v, INK, 34)
    pen.tag((760, 900), 'UPHILL BY AIR PRESSURE', sc.u(2, .72), RED, 30)


def engine_house(pen, sc, x=110, y=830):
    pen.rect((x, y - 320, x + 330, y), fill=BRICK, width=4)
    pen.poly([(x - 20, y - 318), (x + 165, y - 430), (x + 350, y - 318)], fill=DARK, width=4)
    pen.rect((x + 26, y - 565, x + 90, y - 360), fill=BRICK, width=4)
    for k in range(5):
        v = ((sc.t * .45) + k / 5) % 1
        pen.circle((x + 58 + 90 * v, y - 590 - 40 * v), 16 + 30 * v, fill=(150, 152, 150, int(200 * (1 - v))), outline=None)
    # window into the engine: flywheel and beam
    pen.rect((x + 40, y - 270, x + 290, y - 40), fill=SKY, width=4)
    c, a = (x + 215, y - 130), sc.t * 3.2
    pen.circle(c, 62, width=8)
    for k in range(3):
        q = a + k * math.pi / 3
        pen.line([(c[0] - 60 * math.cos(q), c[1] - 60 * math.sin(q)), (c[0] + 60 * math.cos(q), c[1] + 60 * math.sin(q))], INK, 4, round_=False)
    tip = (c[0] + 34 * math.cos(a), c[1] + 34 * math.sin(a))
    bx = (x + 90, y - 215 - 22 * math.sin(a))
    pen.line([(x + 90 - 30, y - 215 + 22 * math.sin(a)), (x + 150, y - 215)], INK, 14)
    pen.line([(x + 150, y - 215), tip], DARK, 7)
    pen.rect((x + 55, y - 150 + 18 * math.sin(a), x + 115, y - 60), fill=METAL, width=3)


def s1(sc, im):
    if sc.t < sc.at(1):
        archive(Pen(im), sc, 'house', (420, 265, 1500, 880), sc.at(0))
        return
    pen = Pen(im)
    xp = 560.0
    if sc.t > sc.at(3):
        xp = 560 + 560 * ease((sc.t - sc.at(3, .1)) / (sc.dur - sc.at(3, .1)))
    y = 740
    engine_house(pen, sc, 1500, y + 150)
    # pipe cut open lengthwise; the engine house is ahead of the train
    px0, px1, py0, py1 = 60, 1500, y + 30, y + 150
    pen.rect((px0, py0, px1, py1), fill=WHITE, width=12)
    emptied = sc.u(1, .25, 2.0)
    for k in range(170):
        ax = px0 + 20 + (k * 97.3) % (px1 - px0 - 40)
        ay = py0 + 22 + (k * 41.7) % (py1 - py0 - 44)
        if ax > xp:  # ahead: the air is drawn towards the engines
            if (k % 10) / 10 < .85 * emptied:
                continue
            ax = xp + 30 + (ax - xp - 30 + sc.t * 120 * emptied) % max(30, px1 - xp - 50)
        pen.circle((ax + 3 * math.sin(sc.t * 5 + k), ay + 3 * math.cos(sc.t * 4 + k)), 7, fill=TEAL, outline=None)
    pen.rect((xp - 22, py0 + 8, xp + 22, py1 - 8), fill=INK, radius=8, outline=None)
    pen.line([(xp, py0 + 8), (xp, y - 20)], INK, 14)
    pen.rect((60, y - 4, 1500, y + 8), fill=INK, outline=None)
    carriage(pen, xp, y - 4, xp, .9)
    pen.tag((230, 945), 'ORDINARY AIR', sc.u(2, .1), TEAL, 28)
    if sc.t < sc.at(2):
        for k in range(3):
            xx = 1280 + ((sc.t * 110 + k * 70) % 200)
            pen.arrow((xx - 50, py0 + 60), (xx, py0 + 60), RED, 8, sc.u(1, .2), 22)
        pen.leader((1330, 330), (1590, 600), 'ENGINE HOUSE', sc.u(1, .05), INK, 32)
        pen.tag((1050, 945), 'AIR PUMPED OUT AHEAD', sc.u(1, .45), RED, 32)
    else:
        pen.tag((1050, 945), 'PARTIAL VACUUM AHEAD', sc.u(2, 0), RED, 30)
        push = sc.u(2, .3, .7)
        for k in range(3):
            ay = py0 + 30 + k * 32
            a = max(px0 + 20, xp - 260 + ((sc.t * 90 + k * 30) % 60))
            pen.arrow((a, ay), (xp - 34, ay), RED, 9, push, 24)
        pen.leader((420, 330), (xp - 130, py0 + 30), 'ATMOSPHERIC PRESSURE', sc.u(2, .5), RED, 32)
        if sc.t > sc.at(3):
            pen.tag((1130, 300), 'THE PISTON MOVES INTO THE EMPTIED PIPE', sc.u(3, .15), INK, 30)


def cross_section(pen, sc, cx=760, cy=830, arm=True, flap=0.0, car=True, crack=0.0):
    """End view. The arm leaves the pipe through the slot, offset to one side of the flap."""
    R = 150
    pen.rect((cx - 520, cy + 120, cx + 520, cy + 170), fill=WOOD, width=4)
    for sx in (-1, 1):
        rx = cx + sx * 360
        pen.poly([(rx - 36, cy + 120), (rx + 36, cy + 120), (rx + 16, cy + 92), (rx + 10, cy + 50), (rx + 30, cy + 38),
                  (rx - 30, cy + 38), (rx - 10, cy + 50), (rx - 16, cy + 92)], fill=DARK, width=3)
    pen.circle((cx, cy), R, fill=DARK, width=5)
    pen.circle((cx, cy), R - 26, fill=WHITE, width=4)
    pen.rect((cx - 28, cy - R - 8, cx + 28, cy - R + 36), fill=BG, outline=None)  # the slot
    for sx in (-1, 1):
        pen.rect((cx + sx * 28 - 7, cy - R - 16, cx + sx * 28 + 7, cy - R + 28), fill=DARK, width=3)
    if arm:
        pen.circle((cx, cy), R - 34, fill=METAL, width=5)
        pen.circle((cx, cy), 30, fill=INK, outline=None)
        pen.poly([(cx - 14, cy - 40), (cx + 14, cy - 40), (cx + 14, cy - 250), (cx - 14, cy - 250)], fill=INK)
    hinge = (cx - 42, cy - R - 18)
    ang = -math.radians(72) * flap
    end = (hinge[0] + 92 * math.cos(ang), hinge[1] + 92 * math.sin(ang))
    pen.line([hinge, end], INK, 24)
    pen.line([hinge, end], LEATHER, 17)
    pen.circle(hinge, 9, fill=INK, outline=None)
    if car:
        pen.rect((cx - 440, cy - 290, cx + 440, cy - 245), fill=INK, radius=8, outline=None)
        pen.rect((cx - 400, cy - 560, cx + 400, cy - 290), fill=TOOL, radius=30, width=5)
        for sx in (-1, 1):
            wx = cx + sx * 360
            pen.rect((wx - 26, cy - 245, wx + 26, cy - 40), fill=METAL, radius=16, width=4)
            pen.rect((wx - 40, cy + 16, wx + 40, cy + 38), fill=METAL, width=3)
    return hinge, end


def s2(sc, im):
    if sc.t < sc.at(1):
        u = sc.u(0, .5, .8)
        pen = Pen(im, lerp(1.45, 1.0, ease((sc.t - sc.at(0, .45)) / 1.2)), (760, 830), (760 + 0, 780))
        cross_section(pen, sc, car=sc.t > sc.at(0, .5))
        pen.leader((1400, 900), (860, 830), 'PISTON INSIDE THE PIPE', sc.u(0, .15), RED, 34)
        pen.leader((1450, 450), (1100, 420), 'CARRIAGE ABOVE', u, TEAL, 34)
        return
    if sc.t < sc.at(2):
        pen = Pen(im)
        cross_section(pen, sc)
        v = sc.u(1, .1, .8)
        if v > 0:
            pen.rect((732, 540, 788, 800), fill=None, outline=RED + (int(255 * v),), width=6 + 2 * math.sin(sc.t * 6), radius=8)
        pen.leader((1420, 640), (780, 640), 'FLAT IRON ARM', sc.u(1, .25), RED, 36)
        pen.leader((1400, 960), (1120, 960), 'RAIL AND SLEEPER', sc.u(1, .55), INK, 28)
        pen.leader((250, 960), (640, 900), 'CAST IRON PIPE', sc.u(1, .75), INK, 28)
        return
    if sc.t < sc.at(2, .45):
        pen = Pen(im, lerp(1.6, 2.5, ease((sc.t - sc.at(2)) / 2)), (760, 700), (860, 640))
        cross_section(pen, sc)
        pen.leader((960, 590), (790, 680), 'SLOT', sc.u(2, .08), RED, 40)
        return
    # seen from above: the slot runs the whole length
    pen = Pen(im)
    pen.rect((80, 520, 1840, 760), fill=DARK, radius=40, width=5)
    u = sc.u(2, .48, 1.8)
    pen.rect((110, 624, 110 + 1700 * ease(u), 656), fill=INK, outline=None)
    x = 250 + 1100 * ((sc.t - sc.at(2, .45)) / (sc.dur - sc.at(2, .45)))
    pen.rect((x - 16, 605, x + 16, 675), fill=METAL, width=4)
    pen.tag((960, 420), 'SEEN FROM ABOVE', sc.u(2, .48), INK, 30)
    pen.arrow((960, 860), (115, 860), RED, 6, u)
    pen.arrow((960, 860), (1805, 860), RED, 6, u)
    pen.tag((960, 915), 'ONE OPEN SLOT, THE WHOLE LENGTH OF THE PIPE', sc.u(2, .7), RED, 32)


def valve_side(pen, sc, x, pipe_y=760, wheels=True):
    """Lengthwise view of the valve: the flap rises just ahead of the arm and is pressed shut behind it."""
    pen.rect((60, pipe_y, 1860, pipe_y + 200), fill=DARK, width=5)
    pen.rect((60, pipe_y + 46, 1860, pipe_y + 160), fill=WHITE, width=3)

    def lift(px):
        dx = px - x
        if dx >= 0:
            return 92 * math.exp(-(dx / 190) ** 2)
        return 92 * math.exp(-(dx / 120) ** 2)

    pts = [(px, pipe_y - 10 - lift(px)) for px in range(70, 1860, 12)]
    pen.line(pts, INK, 30)
    pen.line(pts, LEATHER, 22)
    return lift


def s3(sc, im):
    if sc.t < sc.at(1):
        pen = Pen(im, lerp(1.0, 1.9, ease((sc.t - sc.at(0, .2)) / 1.6)), (760, 690), (960, 660))
        cross_section(pen, sc, car=False)
        pen.circle((760, 675), 90 + 8 * math.sin(sc.t * 6), outline=RED, width=6)
        pen.tag((1000, 640), 'AIR CAN GET IN HERE', sc.u(0, .5), RED, 36)
        return
    if sc.t < sc.at(2):
        u = sc.u(1, .1, 1.4)
        pen = Pen(im, 1.0)
        opening = .5 - .5 * math.cos(min(1, max(0, (sc.t - sc.at(1, .45)) / 2.0)) * 2 * math.pi)
        cross_section(pen, sc, cx=560, car=False, flap=opening, arm=False)
        hinge, end = (518, 662), None
        pen.leader((300, 420), (570, 655), 'LEATHER FLAP', sc.u(1, .05), RED, 40)
        archive(pen, sc, 'valve', (1180, 290, 1700, 850), sc.at(1, .3))
        return
    u = (sc.t - sc.at(2)) / (sc.dur - sc.at(2))
    x = lerp(330, 1480, u)
    pen = Pen(im)
    lift = valve_side(pen, sc, x)
    # piston, arm and carriage-mounted rollers
    pen.rect((x - 250, 806, x - 190, 920), fill=INK, radius=8, outline=None)
    pen.line([(x - 205, 860), (x - 20, 860), (x, 700), (x, 420)], INK, 22)
    pen.rect((x - 260, 360, x + 250, 430), fill=TOOL, radius=14, width=5)
    for dx, col in ((150, METAL), (80, METAL)):
        yy = 750 - lift(x + dx) + 36
        pen.line([(x + dx, 420), (x + dx, yy)], DARK, 8)
        wheel(pen, x + dx, yy, 24, x / 24)
    yy = 750 - lift(x - 230) - 30
    pen.line([(x - 230, 420), (x - 230, yy)], DARK, 8)
    wheel(pen, x - 230, yy, 34, x / 34)
    pen.leader((min(1650, x + 420), 540), (x + 130, 750 - lift(x + 130) + 30), 'ROLLERS LIFT THE FLAP', sc.u(2, .1), INK, 30)
    pen.leader((max(330, x - 430), 560), (x - 240, 745), 'PRESSED SHUT AGAIN', sc.u(2, .45), RED, 30)
    pen.tag((960, 960), 'SEALED WITH A GREASY COMPOUND', sc.u(2, .72), TEAL, 28)
    pen.arrow((1560, 300), (1760, 300), TEAL, 7)


def gauge(pen, c, value, u=1.0):
    if u <= 0:
        return
    pen.circle(c, 110, fill=WHITE, width=7)
    for k in range(11):
        a = math.radians(150 + k * 24)
        pen.line([(c[0] + 88 * math.cos(a), c[1] + 88 * math.sin(a)), (c[0] + 102 * math.cos(a), c[1] + 102 * math.sin(a))], INK, 4, round_=False)
    a = math.radians(150 + 240 * value)
    pen.line([c, (c[0] + 82 * math.cos(a), c[1] + 82 * math.sin(a))], RED, 8)
    pen.circle(c, 12, fill=INK, outline=None)
    pen.tag((c[0], c[1] + 160), 'VACUUM', u, INK, 26)


def s4(sc, im):
    pen = Pen(im)
    if sc.t < sc.at(1):
        u = (sc.t - sc.at(0)) / (sc.at(1) - sc.at(0))
        pen = Pen(im, lerp(1.0, 1.12, ease(u)), (960, 680), (960, 660))
        # leather strip seen close up, cracks opening one after the other
        pen.rect((150, 560, 1770, 800), fill=mix(LEATHER, (176, 150, 120), ease(u * 1.6)), radius=30, width=6)
        for k in range(9):
            v = sc.u(0, .25 + k * .07, .5)
            if v > 0:
                x = 260 + k * 175
                zig = [(x, 562), (x + 26, 610), (x - 8, 660), (x + 30, 712), (x + 6, 770 + (k % 2) * 28)]
                pen.line(part(zig, v), INK, 9)
        tear = sc.u(0, .8, .8)
        if tear > 0:
            pen.poly([(1135, 560), (1135 + 80 * tear, 560), (1150, 800)], fill=BG, width=5)
        pen.tag((500, 420), 'DRIED', sc.u(0, .35), RED, 44)
        pen.tag((960, 420), 'CRACKED', sc.u(0, .6), RED, 44)
        pen.tag((1420, 420), 'TORE', sc.u(0, .8), RED, 44)
        return
    if sc.t < sc.at(2):
        u = (sc.t - sc.at(1)) / (sc.at(2) - sc.at(1))
        cross_section(pen, sc, cx=600, car=False, arm=False, flap=.12)
        for k in range(16):
            v = (sc.t * .9 + k / 16) % 1
            x = lerp(940, 600, v) + (k % 3 - 1) * 14 * (1 - v)
            y = lerp(420 + (k % 4) * 30, 700, min(1, v * 1.25))
            pen.circle((x, y), 9, fill=TEAL, outline=None)
        pen.tag((1000, 380), 'AIR LEAKS IN', sc.u(1, .05), TEAL, 36)
        gauge(pen, (1280, 620), lerp(.85, .25, ease(u * 1.5)) + .02 * math.sin(sc.t * 20), sc.u(1, .2))
        v = sc.u(1, .5)
        if v > 0:
            c, a = (1660, 620), sc.t * lerp(4, 11, ease((u - .5) * 2.4))
            pen.circle(c, 110, width=14)
            for k in range(3):
                q = a + k * math.pi / 3
                pen.line([(c[0] - 105 * math.cos(q), c[1] - 105 * math.sin(q)), (c[0] + 105 * math.cos(q), c[1] + 105 * math.sin(q))], INK, 7, round_=False)
            pen.tag((1660, 780), 'ENGINES WORK HARDER', v, RED, 26)
        return
    if sc.t < sc.at(2, .42):
        # the popular story, marked as such
        pen.tag((960, 330), '"RATS ATE THE LEATHER"', sc.u(2, 0, .5), INK, 44)
        bx = 880 + 30 * sc.u(2, 0, 3)
        pen.ellipse((bx - 190, 590, bx + 110, 760), fill=MUT, width=5)
        pen.ellipse((bx + 70, 560, bx + 230, 680), fill=MUT, width=5)
        pen.circle((bx + 115, 560), 34, fill=TOOL, width=5)
        pen.circle((bx + 178, 606), 9, fill=INK, outline=None)
        pen.line([(bx - 185, 700), (bx - 290, 730), (bx - 350, 690), (bx - 430, 710)], INK, 12)
        for fx in (-120, 40):
            pen.line([(bx + fx, 750), (bx + fx + 30, 790)], INK, 14)
        pen.rect((480, 795, 1440, 835), fill=LEATHER, width=4)
        pen.tag((960, 930), 'OFTEN REPEATED', sc.u(2, .16), RED, 34)
        pen.cross((960, 650), 190, sc.u(2, .28, .7))
        return
    pen.tag((960, 300), 'WHAT WENT WRONG', sc.u(2, .42), INK, 36)
    for k, (word, x) in enumerate((('WEATHER', 400), ('SALT AIR', 960), ('POOR SEALING', 1520))):
        v = sc.u(2, .46 + k * .16, .6)
        if v <= 0:
            continue
        pen.circle((x, 620), 210 * ease(v), fill=WHITE, width=5)
        if k == 0:
            pen.circle((x - 40, 560), 56, fill=GOLD, width=4)
            for j in range(6):
                xx = x - 90 + j * 36
                yy = 620 + (sc.t * 150 + j * 41) % 100
                pen.line([(xx, yy), (xx - 10, yy + 26)], BLUE, 7)
        elif k == 1:
            for j in range(3):
                yy = 640 + j * 40
                pen.line([(x - 150 + i * 20, yy + 16 * math.sin(i * .9 + sc.t * 5 + j)) for i in range(16)], BLUE, 8)
            for j in range(9):
                pen.circle((x - 120 + (j * 67) % 250, 500 + (j * 37 + sc.t * 30) % 100), 8, fill=DARK, outline=None)
        else:
            pen.rect((x - 130, 640, x + 130, 690), fill=DARK, width=4)
            pen.line([(x - 120, 620), (x + 120, 585)], LEATHER, 30)
            for j in range(3):
                pen.arrow((x + 40 + j * 40, 500), (x + 30 + j * 40, 590), TEAL, 6)
        pen.tag((x, 890), word, v, RED, 36)


def s5(sc, im):
    pen = Pen(im)
    if sc.t < sc.at(1):
        u = (sc.t - sc.at(0)) / (sc.at(1) - sc.at(0))
        if sc.t > sc.at(0, .56):
            archive(pen, sc, 'relic', (420, 265, 1500, 880), sc.at(0, .56))
            return
        pen.line([(220, 640), (lerp(220, 1700, ease(.2 + u * 2.4)), 640)], INK, 8)
        for x, label, v, up in ((300, 'SEPT 1847: AIR TRAINS RUN', sc.u(0, .06), True),
                                (900, 'MAY 1848: LEATHER FAILS', sc.u(0, .2), False),
                                (1600, 'SEPT 1848: ABANDONED', sc.u(0, .34), True)):
            if v > 0:
                pen.circle((x, 640), 24, fill=RED if x > 500 else TEAL, width=5)
                pen.line([(x, 640), (x, 520 if up else 760)], INK, 3)
                pen.tag((min(1600, max(380, x)), 480 if up else 800), label, v, INK, 32)
        return
    if sc.t < sc.at(2):
        u = (sc.t - sc.at(1)) / (sc.at(2) - sc.at(1))
        x = lerp(420, 1400, u)
        pipe_side(pen)
        track(pen)
        carriage(pen, x, 820, x)
        pen.tag((960, 380), 'THE IDEA WORKED', sc.u(1, .1), TEAL, 48)
        return
    if sc.t < sc.at(2, .5):
        archive(pen, sc, 'closing', (420, 265, 1500, 880), sc.at(2))
        return
    pen = Pen(im, lerp(1.0, 1.2, ease((sc.t - sc.at(2, .5)) / 3)), (960, 650), (960, 640))
    x = lerp(500, 900, sc.u(2, .5, 2.0))
    valve_side(pen, sc, x, 640)
    pen.line([(x, 740), (x, 470)], INK, 22)
    pen.rect((x - 190, 420, x + 190, 480), fill=TOOL, radius=14, width=5)
    pen.tag((960, 330), 'ONE STRIP OF LEATHER', sc.u(2, .62), RED, 48)


def draw(i, sc, im):
    (s0, s1, s2, s3, s4, s5)[i](sc, im)


if __name__ == '__main__':
    render('071', 'THE ATMOSPHERIC RAILWAY', HEADS, draw, HERE / 'out' / '071.mp4')
