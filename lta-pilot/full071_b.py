# Full-length 071, part B: sections 4 to 7.
from full071_a import *
from full071_a import plan as rail_plan


def slope(im, b, deg, x, d, loco=False, car=True, zoom=1.0):
    """Plain steam-railway hill: no pipe."""
    flat = Pen(im)
    flat.rect((-20, 200, 1940, 1100), fill=mix(SKY, BG, .3), outline=None)
    pen = RPen(im, deg, (960, 780), zoom, (960, 780), (960, 780))
    pen.poly([(-600, 820), (2600, 820), (2600, 1700), (-600, 1700)], fill=EARTH, outline=None)
    track(pen, 788, -600, 2600, shift=d)
    if car:
        carriage(pen, x - 470 if loco else x, 788, d, 1.15)
    if loco:
        locomotive(pen, x, 788, 1.35, DARK)
        for k in range(6):
            v = (b.T * .7 + k / 6) % 1
            pen.circle((x + 152 - 200 * v, 470 - 130 * v), 20 + 50 * v, fill=(150, 150, 146, int(170 * (1 - v))), outline=None)
    return pen, flat


# ---------------------------------------------------------------- 4
@shot(4, 0)
def f(b, im):
    pen = Pen(im)
    d = b.t * 60
    scenery(pen, b.sc, 800, d)
    track(pen, 768, shift=d)
    x = lerp(900, 1000, b.u)
    locomotive(pen, x, 768, 2.0, DARK)
    for k in range(7):
        v = (b.T * .6 + k / 7) % 1
        pen.circle((x + 226 - 260 * v, 300 - 60 * v), 26 + 70 * v, fill=(150, 150, 146, int(170 * (1 - v))), outline=None)
    v = b.at(1)
    pen.leader((420, 420), (x - 40, 540), 'HEAVY', v, RED, 56)
    pen.arrow((x + 20, 850), (x + 20, 960), RED, 20, v, 46)
    pen.tag((1560, 420), 'HAULS ITSELF TOO', b.at(1, .5), RED, 40)


full(4, 2, 'brunel')


@shot(4, 3)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 700)
    track(pen, 668)
    locomotive(pen, 1330, 668, 1.3, DARK)
    pen.rect((960, 560, 1110, 640), fill=DARK, width=5)
    for x in (1000, 1070):
        wheel(pen, x, 638, 30, 0)
    for n in range(2):
        carriage(pen, 700 - n * 420, 668, 0, .9)
    v = ease(b.p(1.6, 1.0))
    if v > 0:
        for x0, x1, w, c in ((90, 915, 'THE TRAIN', TEAL), (950, 1560, 'ENGINE AND TENDER: NEARLY HALF THE WEIGHT', RED)):
            pen.line([(x0, 780), (lerp(x0, x1, v), 780)], c, 9)
            for x in (x0, lerp(x0, x1, v)):
                pen.line([(x, 755), (x, 805)], c, 9)
            pen.tag((min((x0 + x1) / 2, 1290), 860), w, b.p(2.2), c, 32)
    pen.tag((960, 330), 'AT 60 MILES AN HOUR', b.p(.3), INK, 42)


def devon(pen, b, u1=1.0, u2=1.0, names=True):
    pen.rect((-200, 100, 2200, 1200), fill=SEA, outline=None)
    land = [(-200, 100), (1560, 100), (1530, 300), (1480, 380), (1440, 470), (1500, 540), (1470, 610), (1390, 660), (1360, 730), (1300, 800),
            (1240, 890), (1100, 930), (980, 900), (860, 960), (700, 920), (560, 960), (470, 880), (380, 930), (-200, 900)]
    pen.poly(land, fill=(226, 217, 192), width=6)
    for k in range(9):
        x, y = 560 + (k % 5) * 90, 430 + (k // 5) * 90 + (k % 2) * 30
        pen.line([(x - 40, y + 20), (x, y - 26), (x + 40, y + 20)], MUT, 5)
    pen.text((820, 590), 'Dartmoor', 'serif', 42, MUT)
    a = [(1440, 350), (1428, 430), (1444, 490), (1478, 545), (1425, 625), (1330, 660), (1230, 670)]
    c = [(1230, 670), (1110, 700), (980, 690), (820, 740), (640, 760), (450, 800)]
    pen.line(part(a, u1), INK, 12)
    if u2 > 0:
        pen.line(part(c, u2), RED, 12)
    if names:
        for p, n, at_, v in ((a[0], 'EXETER', (1640, 340), u1), (a[-1], 'NEWTON', (1120, 590), u1), (c[-1], 'PLYMOUTH', (420, 880), u2 * 2 - 1 if u2 < 1 else 1)):
            if v > 0:
                pen.circle(p, 15, fill=WHITE, width=6)
                pen.tag(at_, n, min(1, v), INK, 36)
    return a, c


@shot(4, 4)
def f(b, im):
    pen = Pen(im)
    devon(pen, b, ease(b.p(.4, 1.6)), ease(b.p(1.8, 1.8)))
    pen.tag((1000, 290), 'SOUTH DEVON RAILWAY', b.p(.2), RED, 42)
    pen.tag((820, 830), 'STEEP HILLS', b.p(3.8), RED, 34)


@shot(4, 5)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(SKY, BG, .3), outline=None)
    v = ease(b.p(.2, 1.6))
    x0, x1, y0 = 180, 1740, 840
    h = (x1 - x0) / 42 * 4
    pen.poly([(x0, y0), (lerp(x0, x1, v), y0), (lerp(x0, x1, v), y0 - h * v)], fill=EARTH, width=7)
    for k in range(43):
        x = lerp(x0, x1, k / 42)
        if x <= lerp(x0, x1, v):
            pen.line([(x, y0), (x, y0 + (34 if k % 6 == 0 else 18))], INK, 4, round_=False)
    pen.tag((960, 930), '42 FEET ALONG', b.p(1.0), INK, 40)
    pen.tag((1650, 600), '1 FOOT UP', b.p(1.6), RED, 40)
    pen.tag((960, 330), 'STEEP FOR A RAILWAY', b.p(.4), RED, 46)
    pen.text((960, 400), 'height drawn four times too tall', 'serif', 30, MUT)


@shot(4, 6)
def f(b, im):
    pen, flat = slope(im, b, 7, lerp(1050, 1180, b.u), b.t * 70, loco=True)
    x0, x1 = 460, 1460
    flat.rect((x0, 288, x1, 348), fill=WHITE, width=5)
    v = ease(b.p(.6, 1.6))
    flat.rect((x0, 288, x0 + (x1 - x0) * .55 * v, 348), fill=RED, width=5)
    flat.rect((x0 + (x1 - x0) * .55 * v, 288, x0 + (x1 - x0) * v, 348), fill=TEAL, width=5)
    if v > .9:
        flat.text((x0 + 275, 318), 'LIFTING ITSELF', 'bold', 30, WHITE)
        flat.text((x0 + 775, 318), 'LIFTING THE TRAIN', 'bold', 30, WHITE)


@shot(4, 7)
def f(b, im):
    pen, flat = hill(im, b, 7, lerp(900, 1120, b.u), sx=1.15)
    flat.tag((960, 300), 'LEAVE THE IRON BEHIND', b.p(.2), RED, 48)


def coins(pen, x, y, n, w=92, h=20, col=GOLD):
    for k in range(int(n)):
        pen.ellipse((x - w / 2, y - k * h - h * 1.7, x + w / 2, y - k * h + h * .3), fill=col, width=4)


@shot(4, 8)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, TOOL, .2), outline=None)
    pen.rect((200, 860, 1720, 890), fill=WOOD, width=5)
    n = 44 * ease(b.p(1.4, 1.8))
    for k in range(4):
        coins(pen, 420 + k * 120, 858, max(0, min(17, n - k * 11)))
    m = 5 * ease(b.p(5.2, .9))
    coins(pen, 1330, 858, m)
    pen.tag((600, 400), '£67,000 SAVED AT THE START', b.p(1.6), TEAL, 38)
    pen.tag((1370, 640), '£8,000 SAVED EVERY YEAR', b.p(5.2), TEAL, 38)
    pen.tag((960, 300), "BRUNEL'S ESTIMATE, 1844", b.p(.3), INK, 38)


full(4, 9, 'stephenson')


@shot(4, 10)
def f(b, im):
    still(b, im, 'stephenson', (150, 262, 780, 890), over=0)
    pen = Pen(im)
    for k, (w, c, v) in enumerate((('IT RUNS', TEAL, b.p(.2)), ('IT DOES NOT PAY', RED, b.at(11)))):
        if v:
            y = 440 + k * 220
            pen.circle((960, y), 58 * ease(v), fill=WHITE, width=7)
            if k == 0:
                pen.line(part([(934, y), (954, y + 24), (990, y - 26)], v), TEAL, 15)
            else:
                pen.cross((960, y), 26, v, width=15)
            pen.tag((1370, y), w, v, c, 54)


@shot(4, 12)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.06), (960, 620), (960, 620))
    pen.rect((-200, 100, 2200, 1200), fill=SKY, outline=None)
    pen.rect((-200, 690, 2200, 1200), fill=EARTH, outline=None)
    pen.rect((-200, 600, 2200, 800), fill=DARK, width=7)
    pen.rect((-200, 624, 2200, 776), fill=WHITE, width=4)
    pen.rect((-200, 576, 2200, 600), fill=LEATHER, width=4)
    for k in range(60):
        v = (b.T * .5 + H(k)) % 1
        x = 40 + (k * .754878 % 1) * 1840
        pen.circle((x + 12 * math.sin(k + b.T * 2), lerp(420, 740, v)), 7, fill=AIR, outline=None)
    pen.line([(160, 880), (1760, 880)], INK, 6)
    for x in (160, 1760):
        pen.line([(x, 855), (x, 905)], INK, 6)
    pen.tag((960, 930), 'ONE MILE', b.p(.4), INK, 40)
    pen.tag((960, 320), '186 CUBIC FEET OF AIR EVERY MINUTE', b.at(12, .5), RED, 44)
    pen.arrow((1600, 700), (1840, 700), RED, 16, b.at(13), 40)
    pen.tag((1560, 480), 'THE PUMP TAKES IT ALL OUT AGAIN', b.at(13, .1), INK, 30)


@shot(4, 14)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 760)
    pipe_side(pen, 786)
    track(pen, 744)
    house_icon(pen, 1660, 764, 3.0, b, on=False)
    pen.cross((1640, 560), 120, b.p(.3), width=18)
    for n in range(4):
        x = min(1330 - n * 390, 1330 - n * 390 - 700 + 520 * min(b.t, 1.4 + n * .3))
        carriage(pen, x, 744, x, .8)
    pen.tag((760, 340), 'ONE ENGINE STOPS, EVERY TRAIN STOPS', b.p(1.2), RED, 42)


def quote(im, b, lines, who, size=62, bg=None):
    pen = Pen(im)
    pen.rect((240, 290, 1680, 930), fill=WHITE, width=5, radius=6)
    pen.text((330, 400), '\u201c', 'serifb', 190, RED)
    n, words = 0, sum(len(l.split()) for l in lines)
    show = words * min(1, b.t / max(.5, min(b.d * .6, 2.8)))
    y = 610 - (len(lines) - 1) * size * .7
    for l in lines:
        out = []
        for w in l.split():
            if n < show:
                out.append(w)
            n += 1
        full_w = font('serif', size * SS).getlength(l) / SS
        pen.text((960 - full_w / 2, y), ' '.join(out), 'serif', size, INK, 'lm')
        y += size * 1.4
    pen.text((960, 860), who, 'bold', 30, MUT)


@shot(4, 15)
def f(b, im):
    quote(im, b, ['the full and entire', 'responsibility'], 'I. K. BRUNEL, REPORT OF 19 AUGUST 1844', 84)


@shot(4, 16, kind='archive', key='brunel+stephenson')
def f(b, im):
    still(b, im, 'brunel', (240, 262, 840, 850), over=0)
    still(b, im, 'stephenson', (1080, 262, 1680, 850), t0=.4)
    pen = Pen(im)
    pen.tag((540, 300), 'YES', b.p(1.4), TEAL, 60)
    pen.tag((1380, 300), 'NO', b.p(2.4), RED, 60)


@shot(4, 17)
def f(b, im):
    """A balance that cannot decide between the air train and the locomotive."""
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, TOOL, .2), outline=None)
    a = math.radians(5 * math.sin(b.t * 1.7))
    c = (960, 470)
    pen.poly([(900, 960), (1020, 960), (972, 480), (948, 480)], fill=WOOD, width=6)
    ends = [(c[0] + s * 520 * math.cos(a), c[1] + s * 520 * math.sin(a)) for s in (-1, 1)]
    pen.line(ends, INK, 24)
    pen.circle(c, 24, fill=GOLD, width=6)
    for x, y in ends:
        pen.line([(x, y), (x - 230, y + 330)], INK, 5)
        pen.line([(x, y), (x + 230, y + 330)], INK, 5)
        pen.rect((x - 260, y + 330, x + 260, y + 356), fill=METAL, width=5)
    x, y = ends[0]
    carriage(pen, x, y + 330, 0, .8)
    x, y = ends[1]
    locomotive(pen, x, y + 330, 1.05, DARK)
    pen.tag((960, 300), 'WHICH ONE WOULD YOU TRUST?', b.p(.2), RED, 46)


# ---------------------------------------------------------------- 5
@shot(5, 0)
def f(b, im):
    pen = Pen(im, b.z(1.08, 1.0), (960, 626), (960, 626))
    rail_plan(pen, b)
    # the other railway comes across
    y1 = lerp(100, 1200, ease(b.p(1.2, 1.8)))
    for x in (860, 1060):
        pen.rect((x - 16, 100, x + 16, min(y1, 500)), fill=METAL, width=4)
        if y1 > 780:
            pen.rect((x - 16, 760, x + 16, y1), fill=METAL, width=4)
    v = b.at(1, .35)
    pen.cross((960, 626), 120, v, width=26)
    pen.tag((960, 300), 'ANOTHER TRACK CANNOT CROSS', b.at(1, .3), RED, 44)
    pen.leader((400, 950), (420, 700), 'THE PIPE IS IN THE WAY', b.p(.4), INK, 36)


def flyover(pen, b, x_train=None, men=False, loco=False, drop=0.0):
    pen.rect((-20, 200, 1940, 1100), fill=mix(SKY, BG, .3), outline=None)
    pen.rect((-20, 900, 1940, 1100), fill=EARTH, width=0, outline=None)
    top = lambda x: 880 - 250 * ease((x - 100) / 620) if x < 960 else 880 - 250 * ease((1820 - x) / 620)
    for x in range(200, 1760, 84):
        if 850 < x < 1070:
            continue
        t = top(x)
        if t < 868:
            pen.line([(x, 905), (x, t + 36)], WOOD, 17, round_=False)
            pen.line([(x - 40, 905), (x + 44, t + 40)], mix(WOOD, INK, .2), 7, round_=False)
    pts = [(x, top(x)) for x in range(-40, 1961, 20)]
    pen.line([(x, y + 26) for x, y in pts], WOOD, 24, round_=False)
    pen.line([(x, y + 4) for x, y in pts], DARK, 22, round_=False)
    # the Brighton line below, coming at us
    pen.rect((880, 760, 1040, 890), fill=DARK, width=5, radius=16)
    pen.circle((960, 812), 52, fill=METAL, width=5)
    pen.rect((948, 720, 972, 762), fill=DARK, width=4)
    for x in (905, 1015):
        pen.line([(x, 890), (x + (x - 960) * 1.2, 1000)], METAL, 9)
    if x_train is not None:
        q = math.degrees(math.atan2(top(x_train - 60) - top(x_train + 60), 120))
        return top, q
    return top, 0


@shot(5, 2)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.06), (960, 640), (960, 640))
    x = lerp(120, 1500, ease(b.u))
    top, q = flyover(pen, b, x)
    rp = RPen(im, q, (x, top(x)), pen.z, pen.focus, pen.at)
    carriage(rp, x, top(x) - 4, x, .6)
    pen.leader((400, 420), (640, 660), 'WOODEN BRIDGE', b.p(.6), RED, 42)
    pen.leader((1500, 420), (990, 800), 'BRIGHTON LINE BELOW', b.p(2.2), INK, 36)


@shot(5, 3)
def f(b, im):
    pen = Pen(im)
    v = min(1, b.t / 3.4)
    x = 200 + 330 * (1 - (1 - v) ** 2) - (34 * max(0, b.t - 4) if b.t > 4 else 0)
    help_ = b.at(5)
    if help_:
        x = 480 + 420 * ease((b.sc.t - b.sc.at(5, .3)) / 3.4)
    top, q = flyover(pen, b, x)
    rp = RPen(im, q, (x, top(x)))
    carriage(rp, x, top(x) - 4, x, .6)
    if help_:
        for k in range(3):
            mx = x - 170 - k * 46
            y = top(mx) - 4
            s = 6 * math.sin(b.T * 9 + k * 2)
            pen.circle((mx + 12, y - 92), 14, fill=TOOL, width=4)
            pen.line([(mx + 6, y - 76), (mx - 8, y - 36)], INK, 13)
            pen.line([(mx + 4, y - 68), (mx + 44, y - 62)], INK, 8)
            pen.line([(mx - 8, y - 36), (mx + 8 + s, y)], INK, 9)
            pen.line([(mx - 8, y - 36), (mx - 28 - s, y)], INK, 9)
        lx = x - 420
        ly = top(lx) - 4
        if b.at(5, .5):
            rl = RPen(im, math.degrees(math.atan2(top(lx - 60) - top(lx + 60), 120)), (lx, ly))
            locomotive(rl, lx, ly, .8, DARK)
    pen.tag((960, 300), 'A BRIDGE IS A HILL', b.p(.2) if not b.at(4) else 0, INK, 44)
    pen.tag((960, 300), 'STALLED' if not help_ else 'PUSHED BY HAND, OR BY STEAM', b.at(4), RED, 46)


@shot(5, 6)
def f(b, im):
    pen = Pen(im, 1.5, (1650, 700), (960, 660))
    pen.rect((900, 100, 2500, 1200), fill=mix(SKY, BG, .3), outline=None)
    engine_house(pen, b.sc, 1500, 860)
    pen.line([(1700, 700), (1730, 736), (1706, 760), (1744, 800)], RED, 9)
    fl = Pen(im)
    fl.cross((1040, 700), 170, b.p(0, .5), width=20)
    fl.tag((400, 340), 'ENGINES BROKE', b.p(.1, .3), RED, 46)


def frost_flap(pen, b, frost=1.0, gap=1.0):
    """End view close up: a frozen flap that will not close."""
    cross_section(pen, b.sc, cx=700, cy=800, arm=False, car=False, piston=False, flap=.42 * gap)
    if frost:
        for k in range(26):
            a = k * 2.4
            x, y = 640 + (k * .754878 % 1) * 150, 600 + (k * .56984 % 1) * 46 - (k * .754878 % 1) * 50 * gap
            r = (3 + k % 4) * frost
            for j in range(3):
                q = a + j * math.pi / 3
                pen.line([(x - r * math.cos(q), y - r * math.sin(q)), (x + r * math.cos(q), y + r * math.sin(q))], WHITE, 2, round_=False)


def snow(pen, b, n=70, y1=1000):
    for k in range(n):
        x = (k * .754878 % 1 * 1960 + 30 * math.sin(b.T + k)) % 1960 - 20
        y = 230 + (k * .56984 % 1 * 780 + b.T * (60 + k % 5 * 14)) % (y1 - 230)
        pen.circle((x, y), 5 + k % 4, fill=WHITE, outline=None)


@shot(5, 7)
def f(b, im):
    pen = Pen(im, b.z(2.0, 2.3), (720, 640), (820, 640))
    pen.rect((-600, 100, 2600, 1300), fill=(206, 218, 222), outline=None)
    frost_flap(pen, b)
    fl = Pen(im)
    snow(fl, b)
    fl.tag((960, 290), 'FROZEN HARD, WILL NOT CLOSE', b.p(.3), BLUE, 44)


full(5, 8, 'croydon')


@shot(5, 8, .55)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 760)
    track(pen, 744)
    v = ease(b.t / 3.4)
    for k in range(5):
        x = 200 + k * 380
        up = max(0, v * 5 - k)
        y = 800 - 260 * min(1, up)
        if up < 1.6:
            pen.rect((x - 170, y, x + 170, y + 70), fill=DARK, width=5)
            pen.rect((x - 170, y + 12, x + 170, y + 22), fill=mix(DARK, SHINE, .5), outline=None)
    pen.tag((960, 330), 'MAY 1847: PIPES PULLED OUT', b.p(.2), RED, 48)


@shot(5, 9)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, TOOL, .2), outline=None)
    pen.circle((960, 620), 230, fill=DARK, width=8)
    pen.circle((960, 620), 190, fill=WHITE, width=6)
    v = b.at(10)
    if not v:
        pen.cross((960, 620), 250, b.p(.3), width=30)
        pen.tag((960, 310), 'DEAD?', b.p(.2), RED, 60)
    else:
        for k in range(16):
            a = k * math.pi / 8 + b.T
            pen.arrow((960 + 120 * math.cos(a), 620 + 120 * math.sin(a)), (960 + 176 * math.cos(a), 620 + 176 * math.sin(a)), AIR, 7, 1, 20)
        pen.tag((960, 310), 'NOT YET', v, TEAL, 60)


full(5, 11, 'map_fr')


@shot(5, 11, .55)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=EARTH, outline=None)
    for x, r, w, v in ((560, 170, '15 INCHES', b.p(0)), (1330, 283, '25 INCHES', b.p(.6))):
        if v:
            k = ease(v)
            pen.circle((x, 900 - r), (r + 22) * k, fill=DARK, width=6)
            pen.circle((x, 900 - r), r * k, fill=WHITE, width=5)
            pen.tag((x, 900 - r), w, v, RED if x > 900 else INK, 42)
    pen.tag((560, 480), 'ENGLAND, IRELAND', b.p(.2), INK, 32)
    pen.tag((900, 320), 'SAINT-GERMAIN', b.p(.9), RED, 36)


@shot(5, 12)
def f(b, im):
    x = lerp(200, 1240, ease(b.u))
    pen, rp = dalkey(im, b, x, x, load_=2)
    pen.tag((740, 330), 'ONE SHORT, STEEP HILL', b.p(.3), TEAL, 46)
    pen.tag((740, 430), 'NEAR PARIS', b.p(1.0), INK, 34)


def bars(pen, b, rows, t0=0.0, y0=430, step=170, x0=520, x1=1720, a0=1840, a1=1862):
    X = lambda yr: lerp(x0, x1, (yr - a0) / (a1 - a0))
    for yr in range(a0, a1 + 1, 5):
        pen.line([(X(yr), y0 - 60), (X(yr), y0 + step * len(rows) - 60)], mix(BG, MUT, .35), 3, round_=False)
        pen.text((X(yr), y0 + step * len(rows) - 30), str(yr), 'sans', 28, MUT)
    for k, (n, a, z, c, t) in enumerate(rows):
        v = ease((b.t - t) / 1.0)
        pen.text((x0 - 40, y0 + k * step), n, 'bold', 32, INK, 'rm')
        if v > 0:
            pen.rect((X(a), y0 + k * step - 36, lerp(X(a), X(z), v) + 8, y0 + k * step + 36), fill=c, width=5, radius=6)


@shot(5, 13)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, TOOL, .15), outline=None)
    bars(pen, b, [('LONDON, CROYDON', 1846, 1847.4, RED, -1), ('SAINT-GERMAIN', 1847.3, 1860.5, TEAL, .1)], y0=520)
    pen.tag((1330, 330), '13 YEARS', b.p(.7), TEAL, 56)


@shot(5, 14)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(SKY, BG, .3), outline=None)
    v = b.at(15)
    pen.poly([(180, 560), (560, 440), (640, 440), (640, 600), (180, 600)], fill=EARTH, width=5)
    pen.line([(180, 556), (560, 436)], DARK, 16)
    house_icon(pen, 600, 440, 1.0, b)
    pen.tag((1240, 480), 'ONE HILL, ONE ENGINE: WORKED', v, TEAL, 42)
    w = b.at(16)
    if w:
        pen.rect((180, 850, 1740, 900), fill=EARTH, width=5)
        pen.line([(180, 846), (lerp(180, 1740, ease(w)), 846)], DARK, 16)
        for k in range(8):
            u_ = b.at(16, .1 + k * .06)
            if u_:
                house_icon(pen, 250 + k * 205, 846, .9, b, on=False)
                pen.tag((345 + k * 205, 800), '?', u_, RED, 30) if k < 7 else None
        pen.tag((960, 680), 'A LONG LINE, STOPS, CROSSINGS', w, RED, 42)


@shot(5, 17)
def f(b, im):
    pen = Pen(im)
    devon(pen, b, ease(b.p(.2, 1.6)), 0)
    pen.tag((960, 300), 'TWENTY MILES OF IT', b.p(.3), RED, 48)


# ---------------------------------------------------------------- 6
@shot(6, 0)
def f(b, im):
    pen = Pen(im, 1.5, (1370, 520), (1000, 620))
    a, c = devon(pen, b, 1, 0, names=False)
    for k in range(8):
        v = b.p(.5 + k * .4, .4)
        i = k / 7 * (len(a) - 1)
        j = min(len(a) - 2, int(i))
        x, y = lerp(a[j][0], a[j + 1][0], i - j), lerp(a[j][1], a[j + 1][1], i - j)
        if v:
            pen.circle((x, y), 7, fill=WHITE, width=4)
            house_icon(pen, x + 44, y + 20 - 30 * (1 - ease(v)), .42)
    fl = Pen(im)
    fl.tag((1480, 330), 'EXETER', 1, INK, 34)
    fl.tag((560, 840), 'NEWTON', 1, INK, 34)
    fl.tag((420, 320), 'EVERY 3 MILES', b.p(1.0), RED, 48)


@shot(6, 1, kind='archive', key='house2')
def f(b, im):
    still(b, im, 'house2')
    Pen(im).tag((960, 300), 'AN ENGINE HOUSE IN DISGUISE', b.p(.6), INK, 34)


full(6, 2, 'dawson')


@shot(6, 2, .55)
def f(b, im):
    pen = Pen(im)
    devon(pen, b, ease(b.p(0, 3.2)), 0)
    pen.tag((700, 290), 'SEPT 1847: PUBLIC AIR TRAINS', b.p(.1), TEAL, 38)
    pen.tag((700, 380), 'WINTER: ALL THE WAY TO NEWTON', b.p(2.0), TEAL, 34)


@shot(6, 3)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.08), (960, 620), (960, 620))
    pen.rect((-200, 100, 2200, 1200), fill=mix(TOOL, WOOD, .3), outline=None)
    d = b.T * 260
    for x in (260, 760, 1260):
        pen.rect((x, 290, x + 400, 620), fill=SEA, width=9, radius=18)
        for k in range(5):
            hx = (k * 260 - d) % 1300 - 200
            if x + 30 < x + hx < x + 370:
                pen.poly([(x + hx - 30, 612), (x + hx, 540), (x + hx + 30, 612)], fill=HILL2, outline=None)
        pen.rect((x + 8, 590, x + 392, 612), fill=HILL2, outline=None)
    pen.rect((-200, 800, 2200, 1200), fill=mix(RED, INK, .35), width=6)
    bob = 2 * math.sin(b.T * 2)
    for k, (x, hat, col) in enumerate(((420, 'top', DARK), (800, 'bonnet', TEAL), (1180, 'top', mix(DARK, WOOD, .4)), (1520, 'bonnet', GOLD))):
        y = 640 + bob
        pen.poly([(x - 110, 1040), (x - 84, y + 90), (x, y + 60), (x + 84, y + 90), (x + 110, 1040)], fill=col, width=6)
        pen.circle((x, y), 56, fill=(222, 190, 158), width=6)
        if hat == 'top':
            pen.rect((x - 44, y - 130, x + 44, y - 40), fill=INK, outline=None, radius=6)
            pen.rect((x - 72, y - 50, x + 72, y - 34), fill=INK, outline=None, radius=6)
        else:
            pen.poly([(x - 74, y + 10), (x - 60, y - 58), (x, y - 86), (x + 60, y - 58), (x + 74, y + 10), (x + 44, y - 26), (x - 44, y - 26)], fill=mix(col, WHITE, .5), width=5)
        for s in (-1, 1):
            pen.circle((x + s * 18, y - 4), 5, fill=INK, outline=None)
        pen.arc((x, y + 12), 20, 20, 160, INK, 5)
    fl = Pen(im)
    for k, (w, v) in enumerate((('NO COKE DUST', b.at(4)), ('NO SULPHUR', b.at(4, .3)), ('SMOOTH', b.at(4, .65)))):
        fl.tag((480 + k * 480, 940), w, v, TEAL, 40)


@shot(6, 5)
def f(b, im):
    pen = Pen(im)
    d = b.t * 1000
    scenery(pen, b.sc, 800, d)
    pipe_side(pen, 822, shift=d)
    track(pen, 784, shift=d)
    for n in range(2):
        carriage(pen, 900 - n * 460, 784, d, 1.0)
    dial(pen, (1530, 500), 210, 64 * ease(b.t / 2), 80, 'MPH', 1)
    for j in range(10):
        yy, xx = 480 + (j * 53) % 290, (j * 331 - b.t * 2100) % 2300 - 200
        pen.line([(xx, yy), (xx + 200, yy)], WHITE, 4, round_=False)
    pen.tag((640, 330), '64 MPH AVERAGE OVER 3 MILES', b.p(.8), RED, 42)


@shot(6, 6)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, TOOL, .15), outline=None)
    show = 884 * ease(b.t / 3.6)
    good = 790 * ease((b.sc.t - b.sc.at(7)) / 2.4)
    for k in range(884):
        if k >= show:
            break
        x, y = 150 + (k % 52) * 31.5, 390 + (k // 52) * 28
        pen.rect((x, y, x + 24, y + 18), fill=TEAL if k < good else (mix(METAL, BG, .3) if good == 0 else RED), outline=None)
    pen.tag((560, 310), f'{int(show)} AIR TRAINS', 1, INK, 46)
    pen.tag((1330, 310), f'{int(good)} ON TIME OR EARLY', b.at(7), TEAL, 46)


@shot(6, 10)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 760)
    house_icon(pen, 700, 860, 4.2, b)
    g = min(1, b.t / 3.5)
    for k in range(int(130 * g)):
        row = int((math.sqrt(8 * k + 1) - 1) / 2)
        col = k - row * (row + 1) // 2
        if row > 14:
            break
        r = 22
        pen.circle((1370 + (col - row / 2) * 40 + (k * 7) % 9, 470 + row * 27), r + k % 5, fill=mix(INK, DARK, (k % 3) * .3), width=3)
    pen.tag((1370, 330), 'CLUE 1: THE COAL', b.at(10), RED, 48)


@shot(6, 11)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 760)
    pipe_side(pen, 786)
    track(pen, 744)
    house_icon(pen, 1640, 762, 3.2, b)
    late = b.at(12)
    clock(pen, (960, 420), 130, 600 + 9 * b.t)
    for k in range(6):
        xx = (b.T * 220 + k * 300) % 1560
        pen.arrow((xx, 828), (xx + 66, 828), WHITE, 11, b.p(.3), 28)
    pen.tag((1500, 290), 'PUMPING ALREADY', b.p(.5), RED, 36)
    pen.tag((330, 460), 'TRAIN NOT HERE YET', b.p(1.6), INK, 34)
    if late:
        # telegraph posts with the wire cut short of the engine house
        for x in (120, 420, 720, 1020):
            pen.line([(x, 744), (x, 590)], WOOD, 12, round_=False)
            pen.line([(x - 30, 606), (x + 30, 606)], WOOD, 8, round_=False)
        pen.line([(-20, 612), (1020, 612), (1110, 640)], INK, 4, round_=False)
        pen.cross((1200, 640), 44, b.at(12, .3), width=14)
        pen.tag((560, 560), 'TELEGRAPH, NOT CONNECTED', b.at(12, .3), RED, 34)


@shot(6, 13)
def f(b, im):
    pen = Pen(im, 1.5, (1650, 700), (1200, 640))
    pen.rect((700, 100, 2500, 1300), fill=mix(SKY, BG, .3), outline=None)
    engine_house(pen, b.sc, 1500, 880)
    fl = Pen(im)
    fl.rect((-20, 900, 1940, 1100), fill=EARTH, width=5)
    x, y = 420, 900
    fl.poly([(x - 80, y), (x - 66, y - 250), (x + 66, y - 250), (x + 80, y)], fill=TEAL, width=6)
    fl.circle((x, y - 310), 56, fill=(222, 190, 158), width=6)
    fl.rect((x - 62, y - 376, x + 62, y - 338), fill=INK, outline=None, radius=10)
    fl.line([(x + 60, y - 230), (x + 190, y - 300 + 12 * math.sin(b.T * 3))], TEAL, 32)
    fl.rect((x + 190, y - 420, x + 206, y), fill=METAL, width=4)
    fl.circle((x + 198, y - 430), 24, fill=RED, width=5)
    fl.tag((400, 320), 'KEEPS PUMPING', b.at(14), RED, 44)
    fl.tag((1000, 950), 'NOBODY CAN TELL HIM THE TRAIN IS LATE', b.p(.4), INK, 32)


@shot(6, 14, .4)
def f(b, im):
    pen = Pen(im, b.z(1.3, 1.6), (800, 640), (900, 640))
    pen.rect((-600, 100, 2600, 1300), fill=SKY, outline=None)
    pen.rect((-600, 600, 2600, 1300), fill=DARK, width=7)
    pen.rect((-600, 640, 2600, 900), fill=WHITE, width=4)
    pen.rect((-600, 566, 2600, 600), fill=LEATHER, width=4)
    for k in range(46):
        v = (b.T * .55 + k * .618) % 1
        x = (k % 5) * 330 + 100 + (k * 13) % 40 * (1 - v)
        pen.circle((x, lerp(400, 860, v)), 8, fill=AIR, outline=None)
    for k in range(5):
        pen.line([(k * 330 + 96, 566), (k * 330 + 108, 600)], INK, 12)
    Pen(im).tag((960, 310), 'AIR CREEPS BACK IN', b.p(.2), TEAL, 48)


@shot(6, 15)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 700)
    pipe_side(pen)
    track(pen)
    engine_house(pen, b.sc, 1430, 812)
    x = lerp(-500, 1000, ease(b.t / 4.5))
    for k in range(2):
        carriage(pen, x - k * 470, 812, x, 1.0)
    pen.tag((760, 300), 'CLUE 2: THE POWER', b.p(.2), RED, 46)


@shot(6, 16, .3)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, TOOL, .15), outline=None)
    pen.tag((960, 300), 'CLUE 2: THE POWER', 1, RED, 46)
    base = 900
    pen.line([(400, base), (1520, base)], INK, 7)
    for x, val, w, c, v in ((700, 300, 'SHOULD NEED', TEAL, b.at(16, .4, 1.2)), (1220, 865, 'WAS USING', RED, b.at(17, .2, 1.6))):
        if v:
            h = val * .56 * ease(v)
            pen.rect((x - 130, base - h, x + 130, base), fill=c, width=6)
            pen.text((x, base - h - 34), f'{int(val * ease(v))} HP', 'bold', 48, c)
            pen.text((x, 948), w, 'bold', 34, INK)
    pen.tag((960, 560), 'x 3', b.at(18), RED, 80)


@shot(6, 19)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.7), (960, 640), (960, 640))
    flap_iso(pen, b, plates=1, grease=1)
    k = .5 + .5 * math.sin(b.T * 6)
    Pen(im).circle((960, 640), 210, outline=mix(RED, GOLD, k), width=16)
    Pen(im).tag((960, 310), 'SOMEWHERE HERE', b.p(.2), RED, 48)


# ---------------------------------------------------------------- 7
full(7, 0, 'pub')


def rat(pen, x, y, s=1.0, t=0.0, flip=1, col=MUT):
    X = lambda dx: x + dx * s * flip
    bob = 4 * math.sin(t * 9) * s
    pen.line([(X(-150), y - 40 * s), (X(-230), y - 20 * s), (X(-290), y - 60 * s), (X(-360), y - 40 * s)], INK, 9 * s)
    for a, b_ in ((-150, 110), (70, 230)):
        lo, hi = sorted((X(a), X(b_)))
        pen.ellipse((lo, y - (150 if a < 0 else 160) * s + (0 if a < 0 else bob), hi, y - (0 if a < 0 else 50) * s + (0 if a < 0 else bob)), fill=col, width=5 * s)
    pen.poly([(X(195), y - 130 * s + bob), (X(270), y - 86 * s + bob), (X(190), y - 66 * s + bob)], fill=col, width=5 * s)
    pen.circle((X(112), y - 158 * s + bob), 30 * s, fill=TOOL, width=5 * s)
    pen.circle((X(176), y - 116 * s + bob), 8 * s, fill=INK, outline=None)
    pen.circle((X(270), y - 86 * s + bob), 8 * s, fill=RED, outline=None)
    for d in (-90, 40):
        pen.line([(X(d), y - 16 * s), (X(d + 30), y + 4 * s)], INK, 10 * s)


@shot(7, 1)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.15), (960, 700), (960, 680))
    pen.rect((-200, 100, 2200, 1200), fill=mix(BG, TOOL, .3), outline=None)
    pen.rect((-200, 800, 2200, 860), fill=LEATHER, width=6)
    pen.rect((-200, 860, 2200, 1200), fill=DARK, width=6)
    rat(pen, lerp(-300, 880, ease(b.t / 1.0)), 800, 1.7, b.T)
    pen.line([(-200, 800), (2200 * b.at(2, .5, 1.0) - 200, 800)], GOLD, 16, round_=False)
    f_ = Pen(im)
    f_.tag((960, 300), 'RATS', b.p(.1, .3), RED, 72)
    f_.tag((960, 930), 'GREASED LEATHER', b.at(2, .2), INK, 42)


@shot(7, 3)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=(44, 58, 72), outline=None)
    for k in range(40):
        pen.circle((k * .754878 % 1 * 1920, 250 + k * .56984 % 1 * 300), 3, fill=WHITE, outline=None)
    pen.circle((1600, 360), 70, fill=(240, 232, 200), outline=None)
    pen.rect((-20, 760, 1940, 860), fill=DARK, width=6)
    pen.rect((-20, 860, 1940, 1100), fill=mix(EARTH, INK, .55), outline=None)
    eat = b.p(1.4, 2.6)
    for x0, x1 in ((-20, 420), (560 + 60 * eat, 900 - 50 * eat), (1080 + 60 * eat, 1380 - 60 * eat), (1540 + 40 * eat, 1940)):
        pen.rect((x0, 722, x1, 760), fill=LEATHER, width=5)
    rat(pen, 420 + 40 * eat, 722, .75, b.T, 1, (132, 138, 140))
    rat(pen, 1180 - 60 * eat, 722, .8, b.T + .4, -1, (120, 126, 128))
    rat(pen, 1420 - 30 * eat, 722, .7, b.T + .9, 1, (132, 138, 140))
    pen.tag((760, 330), 'THE POPULAR ANSWER', b.p(.5), RED, 46)


@shot(7, 4)
def f(b, im):
    pen = Pen(im, b.z(1.12, 1.0), (960, 600), (960, 610))
    pen.rect((-200, 100, 2200, 1200), fill=mix(TEAL, BG, .72), outline=None)
    pen.rect((560, 300, 1360, 860), fill=GOLD, width=8)
    pen.rect((610, 350, 1310, 810), fill=(44, 58, 72), width=6)
    pen.rect((610, 730, 1310, 810), fill=DARK, outline=None)
    pen.rect((610, 704, 1310, 730), fill=LEATHER, width=4)
    rat(pen, 930, 704, 1.0, b.T)
    pen.line([(960, 240), (880, 300)], INK, 5)
    pen.line([(960, 240), (1040, 300)], INK, 5)


@shot(7, 5)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.06), (960, 620), (960, 620))
    pen.rect((-200, 100, 2200, 1200), fill=mix(BG, TOOL, .3), outline=None)
    pen.poly([(500, 270), (1400, 250), (1430, 980), (520, 990)], fill=WHITE, width=5)
    pen.text((960, 330), 'Local history leaflet', 'serifb', 44, INK)
    for k in range(9):
        if k in (3, 4):
            continue
        pen.line([(580, 400 + k * 62), (1340 - (k * 83) % 220, 400 + k * 62)], (200, 196, 184), 14, round_=False)
    pen.text((960, 612), 'Rats ate the leather valve', 'serif', 46, RED)
    pen.line(part([(560, 652), (1360, 648)], b.p(1.0, .8)), RED, 6)
    pen.tag((1500, 420), 'TRUE?', b.at(6), RED, 70)


def report(pen, b, y=0):
    pen.poly([(470, 262 + y), (1450, 262 + y), (1450, 1100 + y), (470, 1100 + y)], fill=(246, 238, 214), width=5)


@shot(7, 7)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.05), (960, 620), (960, 620))
    pen.rect((-200, 100, 2200, 1200), fill=mix(WOOD, INK, .25), outline=None)
    report(pen, b)
    pen.text((960, 350), 'REPORT TO THE DIRECTORS', 'serifb', 46, INK)
    pen.text((960, 416), 'August 19, 1848', 'serif', 38, INK)
    pen.line([(660, 456), (1260, 456)], INK, 3)
    lines = ('You have called upon me to report to you', 'upon the present state of the', 'Atmospheric apparatus, and particularly', 'upon the circumstances connected with',
             'the partial destruction of the', 'longitudinal valve...')
    n = b.t / .7
    for k, l in enumerate(lines):
        if k < n:
            pen.text((560, 530 + k * 64), l, 'serif', 40, INK, 'lm')
    pen.tag((1600, 340), 'BRUNEL', b.p(.6), RED, 42)
    pen.tag((1660, 900), 'IN PRINT SINCE 1870', b.at(8), TEAL, 32)


@shot(7, 9)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(WOOD, INK, .25), outline=None)
    report(pen, b)
    pen.text((960, 330), 'WHAT THE REPORT BLAMES', 'serifb', 44, INK)
    rows = (('Steam engines', b.at(10)), ('Extreme cold', b.at(11, .2)), ('Extreme heat', b.at(11, .45)), ('Heavy rain', b.at(11, .7)), ('Who should pay', b.at(12)))
    for k, (w, v) in enumerate(rows):
        y = 430 + k * 104
        pen.rect((590, y - 28, 646, y + 28), fill=WHITE, width=5)
        if v:
            pen.line(part([(600, y), (616, y + 18), (644, y - 26)], ease(v)), TEAL if k < 4 else GOLD, 12)
            pen.text((700, y), w, 'serif', 52, INK, 'lm')


@shot(7, 13)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(WOOD, INK, .25), outline=None)
    report(pen, b)
    for k in range(9):
        pen.line([(560, 330 + k * 80), (1360 - (k * 97) % 240, 330 + k * 80)], (206, 196, 168), 18, round_=False)
    x = lerp(620, 1290, .5 + .5 * math.sin(b.t * 2.2))
    y = 420 + 90 * b.t
    pen.circle((x, y), 110, fill=(255, 255, 255, 120), width=16)
    pen.line([(x + 78, y + 78), (x + 190, y + 190)], INK, 30)
    pen.tag((960, 300), 'RATS IN THE REPORT: 0', b.p(.2), RED, 54)


def strip(pen, y0=470, y1=790, black=0.0, x0=-200, x1=2200):
    c = mix(LEATHER, (40, 36, 40), black)
    pen.rect((x0, y0, x1, y1), fill=c, width=7)
    for k in range(90):
        x, y = x0 + k * .754878 % 1 * (x1 - x0), y0 + 20 + k * .56984 % 1 * (y1 - y0 - 40)
        pen.line([(x, y), (x + 26, y + 3)], mix(c, INK, .3), 4, round_=False)
    return c


@shot(7, 15)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.2), (960, 630), (960, 630))
    pen.rect((-200, 100, 2200, 1300), fill=mix(BG, TOOL, .3), outline=None)
    go = ease((b.sc.t - b.sc.at(16, .35)) / 2.4)
    strip(pen, black=0)
    if go > 0:
        for k in range(30):
            r = (120 + (k * 37) % 130) * go
            pen.circle((k * .754878 % 1 * 1960 - 20, 500 + k * .56984 % 1 * 260), min(r, 260), fill=(40, 36, 40), outline=None) if go < .98 else None
        if go >= .98:
            strip(pen, black=1)
    pen.rect((-200, 100, 2200, 466), fill=mix(BG, TOOL, .3), outline=None)
    pen.rect((-200, 794, 2200, 1300), fill=mix(BG, TOOL, .3), outline=None)
    f_ = Pen(im)
    f_.tag((960, 310), 'TAKEN OFF THE LINE', b.at(16), INK, 42)
    f_.tag((960, 930), 'BLACK', b.at(16, .72), RED, 60)


@shot(7, 17)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(BG, TOOL, .3), outline=None)
    for x, bl in ((560, 0), (1360, 1)):
        c = mix(LEATHER, (40, 36, 40), bl)
        pen.poly([(x - 230, 470), (x + 210, 450), (x + 236, 800), (x - 210, 830)], fill=c, width=7)
        for k in range(16):
            pen.line([(x - 180 + (k * 83) % 350, 500 + (k * 47) % 280), (x - 156 + (k * 83) % 350, 503 + (k * 47) % 280)], mix(c, INK, .3), 4, round_=False)
    pen.arrow((830, 630), (1090, 630), RED, 22, b.p(.2), 56)
    pen.text((960, 400 + 6 * math.sin(b.T * 6)), '?', 'serifb', 170, RED)
