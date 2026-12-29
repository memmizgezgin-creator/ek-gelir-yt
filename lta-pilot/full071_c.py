# Full-length 071, part C: sections 8 to 11.
from full071_a import *
from full071_b import frost_flap, snow, slope, bars, coins, quote, rat, strip, devon, report

BLACK = (40, 36, 40)
RUST = (176, 92, 48)


def H(k):
    return math.sin(k * 127.1) * 43758.5 % 1


def wall(pen, col=None):
    pen.rect((-400, 100, 2400, 1400), fill=col or mix(BG, TOOL, .3), outline=None)


# ---------------------------------------------------------------- 8
@shot(8, 0)
def f(b, im):
    pen = Pen(im, b.z(1.7, 2.2), (720, 640), (900, 640))
    wall(pen, (206, 218, 222))
    v = b.at(1, .2, 1.6)
    frost_flap(pen, b, frost=max(.01, v))
    fl = Pen(im)
    snow(fl, b, 80)
    fl.tag((960, 290), 'STIFF, CANNOT CLOSE', b.at(1, .55), BLUE, 46)


@shot(8, 2)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 760)
    pen.rect((-20, 200, 1940, 1100), fill=(214, 226, 230, 110), outline=None)
    pipe_side(pen, 786)
    track(pen, 744)
    for k in range(26):
        pen.ellipse((k * 78 - 40, 772 - k % 3 * 4, k * 78 + 60, 800), fill=WHITE, outline=None)
    for n in range(2):
        carriage(pen, 760 - n * 400, 744, 0, .92)
        pen.rect((560 - n * 400 + 4, 548, 960 - n * 400 - 4, 564), fill=WHITE, outline=None, radius=8)
    snow(pen, b, 60, 760)
    clock(pen, (1500, 480), 150, lerp(360, 800, ease((b.t - 1.0) / 4.6)))
    pen.tag((560, 320), 'JANUARY 1848', b.p(.3), BLUE, 46)
    pen.tag((1500, 690), 'NO AIR TRAINS', b.p(2.6), RED, 38)


@shot(8, 3)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.1), (960, 640), (960, 640))
    wall(pen, (238, 222, 184))
    pen.circle((1560, 380), 90, fill=GOLD, width=6)
    for k in range(12):
        a = k * math.pi / 6 + b.T * .3
        pen.line([(1560 + 118 * math.cos(a), 380 + 118 * math.sin(a)), (1560 + 160 * math.cos(a), 380 + 160 * math.sin(a))], GOLD, 12)
    v = ease(b.p(.2, 2.6))
    pts = [(200 + k * 25, 640 - (34 * math.sin(k * .8) + 22 * math.sin(k * 1.9)) * v) for k in range(60)]
    s = lerp(1, .93, v)
    pts = [(960 + (x - 960) * s, y) for x, y in pts]
    pen.line(pts, INK, 74)
    pen.line(pts, mix(LEATHER, TOOL, .35 * v), 62)
    for k in range(9):
        if v > k / 9:
            x, y = pts[5 + k * 6]
            pen.line([(x, y - 26), (x + 8, y - 6), (x - 4, y + 10)], INK, 5)
    pen.tag((760, 340), 'DROUGHT: SHRUNK AND HARD', b.p(.8), RED, 44)


@shot(8, 4)
def f(b, im):
    pen = Pen(im)
    scenery(pen, b.sc, 700)
    pen.rect((-20, 760, 1940, 850), fill=DARK, width=6)
    pen.rect((-20, 724, 1940, 760), fill=LEATHER, width=5)
    x = lerp(500, 1180, b.u)
    pen.rect((-20, 724, x + 40, 760), fill=mix(LEATHER, GOLD, .35), width=5)
    y = 860
    pen.poly([(x - 150, y), (x - 130, y - 210), (x - 20, y - 210), (x - 10, y)], fill=TEAL, width=6)
    pen.circle((x - 70, y - 262), 48, fill=(222, 190, 158), width=6)
    pen.rect((x - 124, y - 320, x - 18, y - 286), fill=INK, outline=None, radius=10)
    sw = 24 * math.sin(b.T * 7)
    pen.line([(x - 40, y - 190), (x + 40 + sw, y - 130)], TEAL, 28)
    pen.rect((x + 6 + sw, y - 138, x + 90 + sw, y - 114), fill=WOOD, width=4)
    pen.rect((x - 320, y - 96, x - 220, y), fill=METAL, width=5)
    pen.text((x - 270, y - 48), 'OIL', 'bold', 34, INK)
    pen.tag((560, 320), 'SEAL OIL, RUBBED IN BY HAND', b.p(.4), INK, 40)
    v = b.p(3.2, 1.2)
    if v:
        pen.line([(160, 960), (lerp(160, 1760, ease(v)), 960)], RED, 9)
        pen.tag((960, 960), 'MILES OF IT', v, RED, 38)


@shot(8, 5)
def f(b, im):
    pen = Pen(im, b.z(1.0, 2.0), (960, 600), (960, 620))
    flap_iso(pen, b, plates=1, grease=1, black=ease(b.p(.6, 2.4)))
    Pen(im).tag((960, 300), 'ANOTHER CAUSE', b.p(.6), RED, 48)


@shot(8, 6)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.25), (960, 640), (960, 640))
    wall(pen)
    pen.rect((-300, 480, 2300, 800), fill=mix(LEATHER, BLACK, .5), width=7)
    for k in range(34):
        r = 16 + 40 * (.5 + .5 * math.sin(b.T * 1.4 + k)) * b.u
        pen.circle(((k * .754878 + .06 * H(k)) % 1 * 1900 + 10, 520 + (k * .56984 + .12 * H(k + 9)) % 1 * 240), r, fill=BLACK, outline=None)
    pen.text((960, 640), '?', 'serifb', 250, WHITE)


@shot(8, 7)
def f(b, im):
    """The tan pit: skin, oak bark, tannin moving in."""
    pen = Pen(im)
    wall(pen, mix(SKY, BG, .35))
    pen.rect((-20, 860, 1940, 1100), fill=EARTH, outline=None)
    pen.rect((560, 420, 1360, 930), fill=WOOD, width=8)
    rot = b.at(8)
    pen.rect((590, 480, 1330, 905), fill=mix((196, 214, 210), (150, 98, 52), rot), width=4)
    tone = ease((b.sc.t - b.sc.at(8, .3)) / 3.0)
    for n in range(3):
        x = 720 + n * 240
        c = mix((230, 204, 176), LEATHER, tone)
        pen.line([(x, 380), (x, 520)], INK, 5)
        pen.poly([(x - 80, 520), (x + 76, 512), (x + 90, 640), (x + 60, 840), (x + 6, 800), (x - 60, 850), (x - 92, 660)], fill=c, width=6)
    pen.rect((520, 368, 1400, 392), fill=WOOD, width=5)
    if rot:
        for k in range(34):
            v = (b.T * .35 + k * .618) % 1
            n = k % 3
            side = 1 if k % 2 else -1
            pen.circle((720 + n * 240 + side * (118 - 50 * v), 540 + ((k * .754878 + .06 * H(k)) % 1) * 290), 8, fill=GOLD, width=2)
        for k in range(7):
            v = min(1, max(0, (b.sc.t - b.sc.at(8, .1) - k * .12) / .8))
            if v:
                bx, by = lerp(300, 640 + k * 100, v), lerp(520, 480, v) - 160 * math.sin(math.pi * v)
                pen.poly([(bx - 28, by - 10), (bx + 26, by - 16), (bx + 30, by + 8), (bx - 24, by + 14)], fill=mix(WOOD, INK, .3), width=3)
        # oak
        pen.rect((230, 640, 290, 862), fill=mix(WOOD, INK, .3), width=5)
        for dx, dy, r in ((0, 0, 110), (-80, 50, 80), (80, 50, 80)):
            pen.circle((260 + dx, 560 + dy), r, fill=HILL2, width=5)
        pen.tag((260, 930), 'OAK BARK', b.at(8, .6), INK, 36)
        pen.tag((1630, 560), 'TANNIN', b.at(8, .45), RED, 50)
    else:
        pen.tag((960, 300), 'RAW SKIN ROTS', 1, RED, 48)


@shot(8, 9)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.1), (960, 680), (960, 660))
    wall(pen, mix(TEAL, BG, .75))
    pen.rect((-300, 850, 2300, 1300), fill=WOOD, width=6)
    pen.arc((1290, 660), 90, -80, 90, INK, 30)
    pen.poly([(660, 520), (1280, 520), (1240, 760), (1120, 850), (820, 850), (700, 760)], fill=WHITE, width=8)
    pen.ellipse((660, 480, 1280, 560), fill=(122, 66, 34), width=8)
    pen.ellipse((560, 836, 1380, 890), fill=WHITE, width=7)
    for k in range(3):
        pts = [(840 + k * 130 + 22 * math.sin(b.T * 2 + j * .6 + k), 460 - j * 16) for j in range(11)]
        pen.line(pts, WHITE, 9)
    pen.tag((960, 940), 'TANNIN IN TEA', b.p(.5), RED, 42)


def fibres(pen, b, links=1.0, fall=0.0, x0=-100, x1=2020, col=LEATHER, y0=420, black=0.0):
    """Leather close up: skin fibres tied together by tannin."""
    n = 6
    ys = []
    for k in range(n):
        y = y0 + k * 84
        dy = fall * ((k * 37) % 90 - 20) + fall * k * 14
        pts = [(x, y + dy + 9 * math.sin(x * .011 + k * 1.3 + b.T * .5) + fall * 38 * math.sin(x * .006 + k)) for x in range(x0, x1 + 40, 40)]
        c = mix(col, BLACK, black)
        pen.line(pts, INK, 42)
        pen.line(pts, mix(c, WHITE, .12), 32)
        ys.append(pts)
    if links > 0:
        for k in range(n - 1):
            for j in range(3 + k % 2, len(ys[0]) - 2, 5):
                q = ((j * 7 + k * 13) % 29) / 29
                if q > links:
                    continue
                a, c_ = ys[k][j], ys[k + 1][j]
                pen.line([(a[0], a[1] + 14), (c_[0], c_[1] - 14)], INK, 14)
                pen.circle((a[0], (a[1] + c_[1]) / 2), 17, fill=GOLD, width=4)
    return ys


@shot(8, 10)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.12), (960, 640), (960, 640))
    wall(pen)
    v = ease((b.sc.t - b.sc.at(11, .05)) / 1.8)
    fibres(pen, b, links=1 - v, fall=ease((b.sc.t - b.sc.at(11, .3)) / 2.4))
    fl = Pen(im)
    if not b.at(11):
        fl.tag((960, 300), 'TANNIN TIES THE FIBRES', b.p(.2), INK, 44)
    else:
        fl.tag((960, 300), 'TAKE IT OUT', b.at(11), RED, 48)


@shot(8, 12)
def f(b, im):
    pen = Pen(im)
    wall(pen)
    go = ease((b.sc.t - b.sc.at(13)) / 1.0)
    xa, xb = lerp(520, 830, go), lerp(1400, 1090, go)
    mixed = b.at(13, .5)
    if mixed:
        for k in range(12):
            a = k * math.pi / 6
            pen.line([(960 + 200 * math.cos(a), 640 + 200 * math.sin(a)), (960 + (200 + 80 * mixed) * math.cos(a), 640 + (200 + 80 * mixed) * math.sin(a))], INK, 10)
    pen.circle((xa, 640), 130, fill=mix(GOLD, BLACK, mixed), width=8)
    pen.circle((xb, 640), 130, fill=mix(METAL, BLACK, mixed), width=8)
    pen.text((xa, 640), 'TANNIN', 'bold', 40, WHITE if mixed > .5 else INK)
    pen.text((xb, 640), 'IRON', 'bold', 44, WHITE if mixed > .5 else INK)
    pen.tag((960, 320), 'ONE MORE HABIT', b.p(.3) if not b.at(13) else 0, INK, 46)
    pen.tag((960, 320), 'THEY REACT', b.at(13), RED, 52)


@shot(8, 14)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.06), (960, 640), (960, 640))
    wall(pen, WOOD)
    pen.poly([(300, 300), (1330, 280), (1360, 1040), (320, 1050)], fill=(246, 238, 214), width=5)
    # a hand-drawn flourish, then the word
    u = min(1, b.t / 5.2)
    L = [(420 + k * 5.2, 470 + 44 * math.sin(k * .21) * (1 if k < 150 else .4)) for k in range(160)]
    pen.line(part(L, min(1, u * 1.6)), BLACK, 9)
    L2 = [(420 + k * 5.2, 620 + 36 * math.sin(k * .27 + 1)) for k in range(150)]
    pen.line(part(L2, max(0, min(1, u * 1.6 - .6))), BLACK, 9)
    tip = part(L2, max(0, min(1, u * 1.6 - .6)))[-1] if u * 1.6 > .62 else part(L, max(.01, min(1, u * 1.6)))[-1]
    if not b.at(15):
        x, y = tip
        pen.poly([(x, y), (x + 30, y - 46), (x + 210, y - 330), (x + 250, y - 310), (x + 60, y - 28)], fill=WHITE, width=5)
        pen.line([(x, y), (x + 230, y - 320)], INK, 5)
    pen.poly([(1480, 700), (1700, 700), (1760, 950), (1420, 950)], fill=BLACK, width=7)
    pen.rect((1520, 640, 1660, 706), fill=mix(BLACK, SHINE, .2), width=6)
    v = b.at(15)
    if v:
        pen.text((840, 850), 'INK', 'serifb', 230 * (.8 + .2 * ease(v)), BLACK)


def stack(pen, b, rust=0.0, black=0.0, out=0.0, water=1.0):
    """Side cut of the valve: iron plate, wet leather, iron plate."""
    wall(pen, mix(SKY, BG, .4))
    pen.rect((-300, 400, 2300, 500), fill=mix(METAL, RUST, rust * .8), width=6)
    pen.rect((-300, 760, 2300, 860), fill=mix(METAL, RUST, rust * .8), width=6)
    pen.rect((-300, 500, 2300, 760), fill=mix(LEATHER, BLACK, black), width=6)
    for k in range(70):
        x, y = -250 + (k * .754878 + .06 * H(k)) % 1 * 2500, 520 + (k * .56984 + .12 * H(k + 9)) % 1 * 220
        if k % 2 and water:
            pen.circle((x + 10 * math.sin(b.T + k), y), 9, fill=(122, 166, 184), width=2)
        else:
            top = k % 4 == 0
            y2 = lerp(y, 505 if top else 755, out)
            pen.circle((x, y2), 13, fill=mix(GOLD, BLACK, out * .9), width=3)
    if rust:
        for k in range(60):
            x = -250 + (k * .618 + .05 * H(k)) % 1 * 2500
            y = 500 if k % 2 else 760
            r = (10 + k % 9 * 2) * rust
            pen.circle((x, y + (6 if k % 2 else -6)), r, fill=mix(RUST, BLACK, black * .7), outline=None)


@shot(8, 16)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.1), (960, 630), (960, 630))
    stack(pen, b, rust=.25 * b.p(3))
    fl = Pen(im)
    fl.tag((430, 450), 'IRON PLATE', b.at(17, .2), INK, 38)
    fl.tag((430, 630), 'DAMP LEATHER', b.at(17), RED, 38)
    fl.tag((430, 810), 'IRON PLATE', b.at(17, .2), INK, 38)
    day = (b.T * .5) % 1
    c = (1600, 306)
    fl.circle(c, 42, fill=GOLD if day < .5 else (74, 92, 112), width=5)
    fl.text((1665, 306), 'DAY' if day < .5 else 'NIGHT', 'bold', 34, INK, 'lm')


@shot(8, 18)
def f(b, im):
    pen = Pen(im, b.z(1.1, 1.35), (960, 630), (960, 630))
    v = ease(b.p(.2, 3.2))
    stack(pen, b, rust=.25 + .75 * ease(b.p(0, 1.4)), black=ease(b.p(1.2, 2.6)), out=v)
    fl = Pen(im)
    fl.tag((520, 300), 'RUST', b.p(.2), RUST, 48)
    fl.tag((1320, 300), 'PULLS THE TANNIN OUT', b.p(1.6), RED, 42)


@shot(8, 19)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.05), (960, 620), (960, 620))
    wall(pen, mix(WOOD, INK, .25))
    report(pen, b)
    pen.text((960, 340), 'THE LIFE OF', 'serif', 34, INK)
    pen.text((960, 400), 'ISAMBARD KINGDOM BRUNEL', 'serifb', 44, INK)
    pen.text((960, 456), '1870, chapter VI', 'serif', 32, MUT)
    v = b.at(20, .2)
    ls = ('the leather had become converted', 'into an ink-stained and comparatively', 'decomposed tissue')
    n = max(1, int(b.t / .6))
    f_ = font('serif', 46 * SS)
    w0 = f_.getlength('into an ') / SS
    w1 = f_.getlength('ink-stained') / SS
    pen.rect((560 + w0 - 6, 684, 560 + w0 - 6 + (w1 + 12) * ease(v), 740), fill=mix(GOLD, WHITE, .35), outline=None)
    for k, l in enumerate(ls[:n]):
        pen.text((560, 630 + k * 82), l, 'serif', 46, INK, 'lm')


@shot(8, 21)
def f(b, im):
    pen = Pen(im)
    wall(pen)
    pen.rect((-20, 860, 1940, 1100), fill=mix(WOOD, BG, .3), width=5)
    for k in range(6):
        y = 330 + k * 90
        pen.line([(140, y), (1780, y)], mix(BG, MUT, .3), 4, round_=False)
    go = ease((b.sc.t - b.sc.at(22, .1)) / 1.4)
    rat(pen, 620 - 900 * go, 858, 1.2, b.T, 1 if go < .05 else -1)
    v = b.at(22, .15)
    if v:
        x = lerp(2200, 1240, ease(v))
        pen.rect((x - 260, 520, x + 260, 760), fill=mix(METAL, RUST, .5), width=8, radius=10)
        for dx in (-200, 200):
            pen.circle((x + dx, 640), 24, fill=mix(METAL, DARK, .6), width=5)
        for dx in (-100, 100):
            pen.line([(x + dx, 760), (x + dx, 858)], INK, 14)
    pen.tag((620, 480), 'WRONG SUSPECT', b.p(.3) if go < .4 else 0, RED, 46)
    pen.tag((1240, 420), 'THE IRON PLATE', b.at(22, .4), RED, 50)
    if b.at(22, .4):
        pen.tag((500, 600), 'MEANT TO MAKE IT STRONG', b.at(22, .5), INK, 38)


@shot(8, 23)
def f(b, im):
    tear = ease((b.sc.t - b.sc.at(24, .1)) / 1.0)
    pen = Pen(im, b.z(1.0, 1.3), (960, 640), (960, 640))
    wall(pen, SKY)
    crack = ease(b.p(.3, 1.6))
    bend = 40 * crack + 60 * tear
    L = [(-300, 660), (930 - 60 * tear, 660 + bend)]
    R = [(990 + 60 * tear, 660 + bend), (2300, 660)]
    if tear < .05:
        pen.line([L[0], (960, 660 + bend), R[1]], INK, 112)
        pen.line([L[0], (960, 660 + bend), R[1]], BLACK, 100)
        for k in range(4):
            pen.line(part([(960 + (k - 1.5) * 16, 606 + bend), (950 + (k - 1.5) * 22, 650 + bend), (964 + (k - 1.5) * 8, 690 + bend)], crack), WHITE, 7)
    else:
        for s in (L, R):
            pen.line(s, INK, 112, round_=False)
            pen.line(s, BLACK, 100, round_=False)
    for s, sg in ((L, -1), (R, 1)):
        edge = 930 if sg < 0 else 990
        far = edge + sg * 900
        yb = 660 + bend * (1 - 900 / 1240)
        for off in (-86, 86):
            pen.poly([(edge + sg * 60 * tear, 660 + bend + off - 26), (far, yb + off - 26), (far, yb + off + 26), (edge + sg * 60 * tear, 660 + bend + off + 26)], fill=mix(METAL, RUST, .5), width=6)
    if tear > .4:
        for k in range(5):
            o = (b.T * 260 + k * 90) % 450
            pen.arrow((960, 330 + o), (960, 400 + o), AIR, 14, 1, 40)
    fl = Pen(im)
    fl.leader((420, 330), (930, 590), 'WHERE TWO PLATES MEET', b.p(.4), INK, 38)
    fl.tag((1440, 330), 'TORN THROUGH', b.at(24), RED, 48)
    fl.tag((1440, 930), 'AIR GETS IN', b.at(25), TEAL, 46)


# ---------------------------------------------------------------- 9
@shot(9, 0)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.05), (960, 630), (960, 630))
    dip = ease((b.sc.t - b.sc.at(2)) / 1.6) if b.sc.t > b.sc.at(2) else 0
    rise = ease((b.sc.t - b.sc.at(2, .5)) / 1.4) if b.sc.t > b.sc.at(2, .5) else 0
    wall(pen, mix(SKY, BG, .4))
    if b.sc.t < b.sc.at(2):
        pen.rect((-300, 480, 2300, 800), fill=BLACK, width=7)
        for k in range(8):
            pen.line([(100 + k * 260, 490), (130 + k * 260, 640), (90 + k * 260, 790)], WHITE, 8)
        Pen(im).tag((960, 320), 'FIX IT?', b.p(.2), RED, 64)
        return
    pen.rect((560, 640, 1360, 980), fill=DARK, width=8)
    pen.rect((590, 690, 1330, 960), fill=(206, 214, 216), width=4)
    y = lerp(330, 760, dip) - 400 * rise
    pen.line([(960, 100), (960, y - 90)], INK, 9)
    pen.rect((740, y - 90, 1180, y + 90), fill=SHINE if rise > 0 or dip > .95 else mix(METAL, RUST, .5), width=7, radius=8)
    if rise < .4 and y > 600:
        pen.rect((590, 720, 1330, 960), fill=(206, 214, 216), outline=None)
    if rise > .8:
        for k in range(3):
            pen.line([(820 + k * 120, y - 40), (850 + k * 120, y + 40)], WHITE, 9)
    Pen(im).tag((1620, 820), 'MOLTEN ZINC', b.at(2, .1), INK, 40)
    Pen(im).tag((420, 420), 'IRON SHUT AWAY', b.at(2, .7), TEAL, 44)


@shot(9, 3)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=SKY, outline=None)
    pen.rect((-20, 860, 1940, 1100), fill=HILL2, outline=None)
    G = (188, 198, 202)
    v = b.p(.3)
    if v:
        x = 380
        pen.arc((x, 640), 150, 180, 360, INK, 9)
        pen.poly([(x - 150, 640), (x + 150, 640), (x + 104, 900), (x - 104, 900)], fill=G, width=7)
        pen.ellipse((x - 150, 612, x + 150, 668), fill=mix(G, INK, .3), width=7)
        pen.tag((x, 960), 'BUCKET', v, INK, 38)
    v = b.p(1.6)
    if v:
        for k in range(5):
            x = 720 + k * 120
            pen.rect((x - 11, 540, x + 11, 890), fill=G, width=5)
        for j in range(5):
            pen.line([(700, 580 + j * 62), (1220, 580 + j * 62)], mix(G, INK, .3), 7, round_=False)
        pen.tag((960, 960), 'FENCE', v, INK, 38)
    v = b.p(2.6)
    if v:
        x = 1540
        pen.rect((x - 12, 600, x + 12, 890), fill=G, width=5)
        pen.rect((x - 190, 400, x + 190, 620), fill=TEAL, width=8, radius=14)
        pen.text((x, 480), 'EXETER', 'bold', 48, WHITE)
        pen.arrow((x - 90, 560), (x + 90, 560), WHITE, 12, 1, 40)
        pen.tag((x, 960), 'ROAD SIGN', v, INK, 38)
    pen.tag((960, 300), 'STILL DONE TODAY: ZINC ON STEEL', b.p(.2), TEAL, 42)


@shot(9, 4)
def f(b, im):
    pen = Pen(im)
    if b.sc.t < b.sc.at(5):
        wall(pen, WOOD)
        pen.poly([(480, 330), (1440, 310), (1460, 960), (500, 980)], fill=WHITE, width=6)
        for k in range(5):
            pen.line(part([(620, 470 + k * 90), (1300 - k * 50, 470 + k * 90)], b.p(k * .2, .5)), mix(BG, MUT, .5), 14, round_=False)
        pen.tag((960, 400), 'A CURE ON PAPER', b.p(.2), INK, 46)
        return
    devon(pen, b, 1, 0)
    a = [(1440, 350), (1428, 430), (1444, 490), (1478, 545), (1425, 625), (1330, 660), (1230, 670)]
    pen.line(part(a, ease((b.sc.t - b.sc.at(5, .1)) / 2.4)), RED, 22)
    pen.tag((560, 330), 'REPLACE ALL OF IT', b.at(5, .2), RED, 44)
    v = b.at(5, .55)
    if v:
        for k in range(5):
            coins(pen, 330 + k * 110, 800, 10 * ease(v), 90, 18)
        pen.tag((560, 480), '£25,000', v, INK, 72)


@shot(9, 6)
def f(b, im):
    pen = Pen(im)
    wall(pen, mix(BG, TOOL, .15))
    pen.line([(400, 900), (1520, 900)], INK, 7)
    v, w = ease(b.p(.5, .9)), ease(b.p(2.6, 1.6))
    pen.rect((570, 900 - 170 * v, 830, 900), fill=TEAL, width=6)
    pen.rect((1090, 900 - 425 * w, 1350, 900), fill=RED, width=6)
    if w > .9:
        pen.rect((1090, 900 - 510, 1350, 900 - 425), fill=mix(RED, BG, .55), width=6)
        pen.tag((1610, 440), '2.5 TO 3 TIMES', b.p(4.0), RED, 40)
    pen.text((700, 950), 'STEAM', 'bold', 38, INK)
    pen.text((1220, 950), 'AIR', 'bold', 38, INK)
    pen.tag((700, 330), 'COST OF PULLING A TRAIN', b.p(.2), INK, 40)


@shot(9, 7)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=mix(SKY, BG, .3), outline=None)
    pts = [(-40, 850), (900, 840), (1080, 720), (1240, 560), (1330, 540), (1430, 660), (1560, 600), (1700, 470), (1960, 520)]
    pen.poly(pts + [(1960, 1100), (-40, 1100)], fill=EARTH, width=6)
    pen.line(part([(-40, 842), (900, 832)], ease(b.p(.1, 1.2))), DARK, 26, round_=False)
    v = b.at(8)
    pen.tag((430, 740), 'THE PIPE GOT THIS FAR', b.p(.6), INK, 38)
    if v:
        for k in range(9):
            a, c = part([(x, y - 10) for x, y in pts[1:]], (k + .1) / 9)[-1], part([(x, y - 10) for x, y in pts[1:]], (k + .6) / 9)[-1]
            pen.line([a, c], mix(DARK, BG, .35), 10)
        pen.tag((1420, 400), 'THE HILLS IT WAS CHOSEN FOR', v, RED, 40)
        pen.tag((1420, 800), 'NEVER TRIED', b.at(8, .5), RED, 46)


@shot(9, 9)
def f(b, im):
    if b.sc.t < b.sc.at(10):
        still(b, im, 'brunel2', (560, 262, 1360, 890), over=0)
        return
    pen = Pen(im)
    wall(pen, mix(WOOD, INK, .25))
    report(pen, b)
    pen.text((960, 340), 'BRUNEL TO THE DIRECTORS', 'serifb', 42, INK)
    for k, (w, c, v) in enumerate((('Stop the air trains', RED, b.at(10, .1)), ('unless the patent owners pay', INK, b.at(10, .5)), ('to make the valve work.', INK, b.at(10, .75)))):
        if v:
            pen.text((570, 500 + k * 90), w, 'serif', 52, c, 'lm')
    v = b.at(11)
    if v:
        pen.tag((960, 860), 'THEY WOULD NOT', v, RED, 58)


@shot(9, 12)
def f(b, im):
    pen = Pen(im)
    d = 500 * ease(b.t / 5)
    scenery(pen, b.sc, 760, 0)
    pipe_side(pen, 786)
    track(pen, 744)
    x = lerp(500, 1900, ease(b.t / 5.4))
    for n in range(2):
        carriage(pen, x - n * 400, 744, x, .92)
    v = b.p(3.2, 1.6)
    pen.rect((-20, 200, 1940, 1100), fill=(40, 52, 64, int(120 * v)), outline=None)
    pen.tag((760, 330), 'SEPTEMBER 1848: THE LAST ONES', b.p(.3), RED, 46)


@shot(9, 13)
def f(b, im):
    pen = Pen(im)
    wall(pen, mix(BG, TOOL, .15))
    bars(pen, b, [('DEVON', 1847.7, 1848.75, RED, .2), ('IRELAND', 1843.6, 1854.3, TEAL, b.sc.at(14, .1) - b.sc.at(13)), ('FRANCE', 1847.3, 1860.5, TEAL, b.sc.at(15, .1) - b.sc.at(13))], y0=440, step=160)
    v = b.at(16)
    pen.tag((960, 310), 'WAS THE IDEA WRONG?', b.p(.2) if not v else 0, RED, 46)
    pen.tag((960, 310), 'THE AIR DID ITS JOB', v, TEAL, 46)


@shot(9, 17)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.15), (960, 620), (960, 620))
    flap_iso(pen, b, plates=1, grease=1, black=1)
    for k in range(4):
        x = 300 + k * 420
        pen.line([(x, 500), (x + 16, 560), (x - 8, 620), (x + 10, 684)], WHITE, 11)
    Pen(im).tag((960, 310), 'THE SEAL FAILED', b.p(.2), RED, 54)


@shot(9, 18)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.1), (960, 660), (960, 640))
    wall(pen, mix(SKY, BG, .4))
    pen.rect((-300, 720, 2300, 1400), fill=DARK, width=7)
    pen.rect((820, 680, 1100, 1400), fill=INK, outline=None)
    v = .5 + .5 * math.sin(b.t * 2.4)
    y = 660 - 180 * v
    pen.rect((680, y - 34, 1240, y + 20), fill=SHINE, width=7, radius=6)
    pen.tag((960, 320), 'THE SAME SLOT, A BETTER LID?', b.at(19), TEAL, 48)
    pen.leader((1560, 840), (1090, 860), 'SLOT', b.p(.3), INK, 40)


# ---------------------------------------------------------------- 10
full(10, 0, 'carrier')


def deck(pen, b, x, plane=True, steam=True):
    """Side cut of a catapult: deck, slotted cylinder, piston, shuttle, aircraft."""
    pen.rect((-300, 100, 2300, 1300), fill=SKY, outline=None)
    pen.rect((-300, 640, 2300, 690), fill=mix(DARK, INK, .3), width=5)
    pen.rect((-300, 690, 2300, 1400), fill=mix(METAL, DARK, .5), outline=None)
    pen.rect((120, 740, 1820, 940), fill=DARK, width=7)
    pen.rect((140, 764, 1800, 916), fill=WHITE, width=4)
    if steam:
        for k in range(150):
            px = 160 + (k * .754878 + .06 * H(k)) % 1 * 1620
            if px < x - 50:
                pen.circle((px + 5 * math.sin(b.T * 8 + k), 782 + (k * .56984 + .12 * H(k + 9)) % 1 * 116), 9, fill=(200, 120, 90), outline=None)
    pen.rect((x - 44, 768, x + 44, 912), fill=INK, outline=None, radius=8)
    pen.rect((x - 8, 612, x + 30, 780), fill=INK, outline=None)
    pen.rect((x - 40, 596, x + 60, 640), fill=RED, width=5, radius=6)
    if plane:
        X = lambda dx: x + 40 + dx
        pen.poly([(X(-430), 480), (X(-460), 330), (X(-390), 330), (X(-300), 450), (X(60), 440), (X(190), 500), (X(60), 545), (X(-380), 540)], fill=WHITE, width=6)
        pen.poly([(X(-40), 444), (X(10), 400), (X(90), 410), (X(120), 462)], fill=SEA, width=5)
        pen.poly([(X(-250), 505), (X(-20), 505), (X(-90), 535), (X(-290), 535)], fill=METAL, width=5)
        for dx in (-240, 60):
            pen.line([(X(dx), 540), (X(dx), 610)], INK, 10)
            pen.circle((X(dx), 618), 22, fill=DARK, width=5)
        pen.line([(X(60), 600), (X(-10), 612)], INK, 8)


@shot(10, 1)
def f(b, im):
    pen = Pen(im)
    x = 520 + 1000 * ease((b.sc.t - b.sc.at(2, .15)) / 4.6) if b.sc.t > b.sc.at(2, .15) else 520
    deck(pen, b, x)
    v = b.at(2)
    pen.tag((1500, 840), 'CYLINDER WITH A SLOT', b.p(.6) if not v else 0, RED, 38)
    pen.tag((480, 968), 'PISTON', v, INK, 36)
    pen.tag((760, 968), 'ARM', b.at(2, .35), INK, 36)
    pen.tag((1060, 968), 'AIRCRAFT', b.at(2, .7), INK, 36)
    for k, c in enumerate((620, 850)):
        pen.arrow((c + 20, 968), (c + 60, 968), RED, 8, b.at(2, .35 + k * .35), 22)
    pen.tag((960, 290), 'UNDER THE DECK', b.p(.4), INK, 42)


full(10, 3, 'catapult')


@shot(10, 4)
def f(b, im):
    """End view of the slotted cylinder with its steel strip."""
    pen = Pen(im, b.z(1.0, 1.1), (960, 640), (960, 640))
    wall(pen, mix(METAL, DARK, .45))
    pen.circle((960, 760), 290, fill=DARK, width=8)
    pen.circle((960, 760), 220, fill=WHITE, width=6)
    pen.rect((914, 440, 1006, 580), fill=WHITE, outline=None)
    for x in (880, 1006):
        pen.rect((x, 420, x + 34, 566), fill=DARK, width=6)
    s = b.sc.t - b.sc.at(5)
    lift = 0
    if s > 0:
        lift = min(1, s / 1.0) if s < 3.0 else max(0, 1 - (s - 3.0) / .6)
    if lift > .02:
        sc_ = ease(lift)
        pen.circle((960, 760), 205 * sc_, fill=METAL, width=6)
        pen.poly([(936, 760), (936, 470), (1040, 400), (1040, 290), (1090, 290), (1090, 430), (984, 500), (984, 760)], fill=INK, outline=None)
    # the strip rests across the slot, and is held up to one side while the arm goes by
    up, side = 190 * ease(min(1, lift * 2)), 150 * ease(max(0, lift * 2 - 1))
    pen.rect((917 - side, 510 - up, 1003 - side, 556 - up), fill=SHINE, width=6)
    fl = Pen(im)
    fl.leader((420, 340), (935 - side, 530 - up), 'STEEL STRIP', b.p(.3), RED, 46)
    fl.tag((1560, 340), 'STEAM CATAPULT, END VIEW', b.p(.8), INK, 32)
    fl.tag((1560, 760), 'ARM GOES BY' if 0 < s < 3.0 else 'STRIP DROPS BACK', b.at(5, .25), INK, 38) if s > 0 else None


full(10, 6, 'perseus')


@shot(10, 7)
def f(b, im):
    pen = Pen(im)
    run = min(1, b.t / 1.5)
    x = 300 + 1300 * run ** 1.6
    deck(pen, b, x, plane=False)
    pen.rect((1690, 768, 1796, 912), fill=(122, 166, 184), width=4)
    dial(pen, (560, 440), 190, 120 * run ** .8 if b.t < 2.9 else 0, 140, 'KNOTS', 1, 20)
    v = b.at(7, .6)
    if v:
        pen.line([(1600, 980), (1690, 980)], RED, 10)
        pen.tag((1500, 520), 'STOPS IN 5 FEET', v, RED, 48)


@shot(10, 8)
def f(b, im):
    quote(im, b, ['the atmospheric railway with the', 'pressure gradient reversed'], 'SMITHSONIAN AIR & SPACE MAGAZINE', 66)


@shot(10, 9)
def f(b, im):
    pen = Pen(im)
    wall(pen, mix(SKY, BG, .4))
    for y, w, c, xs in ((470, '1848: ORDINARY AIR PUSHES, THIN AIR AHEAD', AIR, .5), (800, '1950: STEAM PUSHES, ORDINARY AIR AHEAD', (200, 120, 90), .5)):
        xp = 500 + 900 * ((b.t * .22) % 1)
        pen.rect((180, y - 70, 1740, y + 70), fill=WHITE, width=0, outline=None)
        for k in range(110):
            px, py = 190 + (k * .754878 + .06 * H(k)) % 1 * 1540, y - 54 + (k * .56984 + .12 * H(k + 9)) % 1 * 108
            behind = px < xp
            if y < 600 and not behind and k % 8:
                continue
            if y > 600 and not behind and k % 3:
                continue
            pen.circle((px + 4 * math.sin(b.T * 5 + k), py), 8, fill=c if behind else AIR, outline=None)
        for yy in (y - 82, y + 70):
            pen.rect((180, yy, 1740, yy + 14), fill=DARK, width=4)
        pen.rect((xp - 22, y - 66, xp + 22, y + 66), fill=INK, outline=None, radius=8)
        pen.tag((960, y - 140), w, b.p(.2 if y < 600 else .9), INK, 36)


@shot(10, 10)
def f(b, im):
    if b.sc.t < b.sc.at(12):
        pen = Pen(im)
        d = b.t * 200
        scenery(pen, b.sc, 700, d)
        pipe_side(pen, shift=-d)
        track(pen, shift=-d)
        for k in range(2):
            carriage(pen, 1200 - k * 470, 812, d, 1.0)
        pen.tag((960, 340), 'A TRAIN ON AIR, TODAY?', b.p(.2), INK, 56)
        pen.tag((960, 450), 'YES', b.at(11), TEAL, 64)
        return


full(10, 12, 'aeromovel')


@shot(10, 13)
def f(b, im):
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=SKY, outline=None)
    x = lerp(620, 1220, ease((b.sc.t - b.sc.at(14, .3)) / 5.0)) if b.sc.t > b.sc.at(14, .3) else 620
    # concrete duct on columns
    for cx in (260, 960, 1660):
        pen.rect((cx - 46, 860, cx + 46, 1100), fill=TOOL, width=5)
    pen.rect((-40, 640, 1960, 860), fill=(196, 194, 186), width=6)
    pen.rect((-40, 676, 1960, 830), fill=WHITE, width=4)
    pen.rect((-40, 624, 1960, 642), fill=DARK, width=4)
    fan = (150, 752)
    for k in range(4):
        a = b.T * 9 + k * math.pi / 2
        pen.poly([fan, (fan[0] + 66 * math.cos(a), fan[1] + 66 * math.sin(a)), (fan[0] + 60 * math.cos(a + .6), fan[1] + 60 * math.sin(a + .6))], fill=TEAL, width=3)
    v = b.at(14)
    if v:
        for k in range(70):
            px = 240 + ((k * .754878 + .06 * H(k)) % 1 * 1500 + b.T * 240) % max(30, x - 280)
            pen.circle((px, 694 + (k * .56984 + .12 * H(k + 9)) % 1 * 118), 8, fill=AIR, outline=None)
    pen.rect((x - 12, 600, x + 12, 690), fill=INK, outline=None)
    pen.rect((x - 16, 684, x + 16, 824), fill=RED, width=5)
    pen.rect((x - 330, 380, x + 330, 590), fill=WHITE, width=7, radius=40)
    for k in range(5):
        pen.rect((x - 290 + k * 120, 420, x - 190 + k * 120, 500), fill=SEA, width=5, radius=10)
    pen.rect((x - 330, 530, x + 330, 552), fill=TEAL, outline=None)
    for dx in (-230, 230):
        pen.circle((x + dx, 600), 26, fill=DARK, width=5)
    pen.tag((960, 300), 'NO MOTOR ON BOARD', b.p(.2), RED, 44)
    pen.tag((330, 930), 'ELECTRIC FAN', b.at(14, .05), TEAL, 36)
    pen.leader((1500, 940), (x, 780), 'PLATE', b.at(14, .55), RED, 40)


@shot(10, 15)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.15), (960, 640), (960, 640))
    wall(pen, SKY)
    C = (196, 194, 186)
    pen.poly([(420, 500), (880, 500), (880, 600), (540, 600), (540, 900), (1380, 900), (1380, 600), (1040, 600), (1040, 500), (1500, 500), (1500, 1020), (420, 1020)], fill=C, width=8)
    pen.rect((544, 604, 1376, 896), fill=WHITE, outline=None)
    v = .5 + .5 * math.sin(b.t * 2.0 - 1.5)
    for s in (-1, 1):
        q = 1.0 * v
        x0 = 960 + s * 84
        pen.line([(x0, 540), (x0 - s * 90 * math.cos(q), 540 + 90 * math.sin(q))], INK, 36)
        pen.line([(x0, 540), (x0 - s * 90 * math.cos(q), 540 + 90 * math.sin(q))], DARK, 24)
    Pen(im).leader((420, 340), (900, 540), 'RUBBER FLAPS', b.p(.2), RED, 46)
    Pen(im).tag((960, 780), 'AIR DUCT', b.p(.6), TEAL, 40)


full(10, 16, 'dawlish')


@shot(10, 17)
def f(b, im):
    pen, flat = slope(im, b, 7, lerp(980, 1240, b.u), b.t * 130, loco=True)
    flat.tag((960, 300), 'THE ENGINE COMES ALONG', b.p(.2), RED, 46)


# ---------------------------------------------------------------- 11
@shot(11, 0)
def f(b, im):
    pen = Pen(im)
    wall(pen, mix(BG, TOOL, .15))
    if b.sc.t < b.sc.at(1):
        pen.poly([(330, 420), (800, 400), (820, 860), (350, 880)], fill=WHITE, width=6)
        for k in range(4):
            pen.line([(410, 560 + k * 74), (740 - k * 40, 556 + k * 74)], mix(BG, MUT, .5), 13, round_=False)
        pen.text((575, 480), 'ZINC', 'serifb', 64, TEAL)
        pen.tag((575, 340), 'A CURE', b.p(.2), TEAL, 46)
        v = b.at(0, .5)
        if v:
            pen.poly([(1180, 560), (1500, 560), (1580, 860), (1100, 860)], fill=LEATHER, width=7)
            pen.poly([(1180, 560), (1130, 480), (1550, 480), (1500, 560)], fill=mix(LEATHER, INK, .3), width=7)
            pen.line([(1190, 562), (1490, 562)], GOLD, 12)
            pen.tag((1340, 340), 'NO MONEY', v, RED, 46)
        return
    v, w = b.at(1), b.at(1, .55)
    pen.rect((140, 330, 920, 900), fill=SKY, width=6)
    pen.rect((1000, 330, 1780, 900), fill=SKY, width=6)
    pipe_side(pen, 750, 143, 917)
    track(pen, 712, 143, 917)
    pen.rect((-20, 326, 137, 904), fill=mix(BG, TOOL, .15), outline=None)
    pen.rect((923, 326, 997, 904), fill=mix(BG, TOOL, .15), outline=None)
    carriage(pen, 530, 712, b.t * 200, .95)
    track(pen, 712, 1003, 1777)
    pen.rect((1783, 326, 1940, 904), fill=mix(BG, TOOL, .15), outline=None)
    pen.rect((923, 326, 997, 904), fill=mix(BG, TOOL, .15), outline=None)
    locomotive(pen, 1390, 712, 1.35, DARK)
    pen.tag((530, 400), 'ONE MORE TRY WITH AIR', v, TEAL, 36)
    pen.tag((1390, 400), 'BACK TO LOCOMOTIVES', w, RED, 36)
    pen.tag((960, 960), 'TELL ME IN THE COMMENTS', b.at(2), INK, 40)


@shot(11, 3)
def f(b, im):
    """End screen: a turning-tower ship on the left, room for the video card on the right."""
    pen = Pen(im)
    pen.rect((-20, 200, 1940, 1100), fill=SKY, outline=None)
    pen.rect((-20, 800, 1940, 1100), fill=SEA, outline=None)
    bob = 7 * math.sin(b.T * 1.3)
    x = 470
    for k in range(2):
        cx = x - 150 + k * 280
        pen.rect((cx - 42, 400 + bob, cx + 42, 740 + bob), fill=WHITE, width=6)
        pen.ellipse((cx - 62, 380 + bob, cx + 62, 414 + bob), fill=METAL, width=6)
        for j in range(3):
            s = ((b.T * 1.2 + j / 3) % 1) * 84 - 42
            pen.line([(cx + s, 418 + bob), (cx + s, 736 + bob)], mix(METAL, BG, .2), 6, round_=False)
    pen.poly([(x - 380, 740 + bob), (x + 400, 740 + bob), (x + 330, 850 + bob), (x - 320, 850 + bob)], fill=DARK, width=7)
    pen.rect((x + 210, 660 + bob, x + 310, 742 + bob), fill=WHITE, width=5)
    for j in range(9):
        wx = (j * 260 + b.T * 40) % 2300 - 200
        pen.arc((wx, 860 + (j % 3) * 60), 46, 200, 340, WHITE, 6)
    for k in range(4):
        o = (b.T * 120 + k * 60) % 240
        pen.arrow((60 + o * .4, 330 + k * 26), (150 + o * .4, 330 + k * 26), WHITE, 7, 1, 20)
    # frame where the end-screen card goes
    pen.rect((1020, 360, 1780, 788), fill=mix(BG, TOOL, .25), width=8, radius=12)
    pen.poly([(1360, 510), (1360, 640), (1470, 575)], fill=RED, outline=None)
    pen.tag((1400, 300), 'WATCH NEXT', b.p(.3), RED, 44)
    pen.tag((1400, 860), 'SUBSCRIBE', b.at(4, .3), INK, 44)


@shot(11, 5)
def f(b, im):
    pen, flat = hill(im, b, 8, lerp(620, 1000, b.u), load_=2)
    v = b.at(6)
    if v:
        for k in range(3):
            o = (b.T * 120 + k * 40) % 90
        x = lerp(620, 1000, b.u)
        for k in range(4):
            a = x - 60 - k * 190 + (b.T * 150) % 100
            pen.arrow((a - 90, 846), (a, 846), WHITE, 18, v, 44)
    flat.tag((960, 300), 'NO ENGINE, A HILL. SO HOW?' if not v else 'THE AIR BEHIND IT PUSHES', b.p(.2), RED if not v else TEAL, 46)


@shot(11, 7)
def f(b, im):
    pen = Pen(im, b.z(1.0, 1.35), (960, 630), (960, 630))
    v = ease(b.p(.4, 4.0))
    stack(pen, b, rust=.3 + .7 * v, black=v, out=v)
    fl = Pen(im)
    fl.tag((960, 300), 'IRON + WET LEATHER = INK', b.p(2.4), RED, 50)
