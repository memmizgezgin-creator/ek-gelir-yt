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


HILL = (206, 209, 190); HILL2 = (190, 196, 176); SEA = (184, 205, 204); EARTH = (190, 172, 140)


def scenery(pen, sc, y, drift=0.0, bottom=1100):
    """Devon shore: sea, two rows of hills, earth under the track. y is the ground line."""
    pen.rect((-400, y - 170, 2400, y), fill=SEA, outline=None)
    for k in range(9):
        xx = (k * 290 - drift * .25 + 12 * math.sin(sc.t + k)) % 2700 - 350
        pen.line([(xx, y - 150 + (k * 37) % 70), (xx + 90, y - 150 + (k * 37) % 70)], PALE, 5, round_=False)
    for col, h, w, sp, base in ((HILL, 165, 640, .4, 130), (HILL2, 92, 470, .8, 60)):
        for k in range(8):
            cx = (k * w * .8 - drift * sp) % (w * 6.4) - w
            pts = [(cx + w * i / 24 - w / 2, y + 4 - (h + (k * 53) % 40) * math.sin(math.pi * i / 24) ** 1.4) for i in range(25)]
            pen.poly(pts, fill=col, outline=None)
    pen.rect((-400, y, 2400, bottom), fill=EARTH, outline=None)
    for k in range(120):
        xx = (k * 173.3 - drift) % 2800 - 400
        yy = y + 60 + (k * 67.7) % 260
        pen.ellipse((xx, yy, xx + 16 + k % 9, yy + 9 + k % 5), fill=mix(EARTH, WOOD, .35), outline=None)
    pen.line([(-400, y), (2400, y)], INK, 4, round_=False)


def carriage(pen, x, y, dist, scale=1.0, wheels=True):
    """Early four-wheeled carriage after the period engravings; y is the rail head."""
    s = scale
    B = lambda x0, y0, x1, y1, **k: pen.rect((x + x0 * s, y + y0 * s, x + x1 * s, y + y1 * s), **k)
    B(-196, -200, 196, -58, fill=TOOL, radius=8 * s, width=4)
    B(-210, -216, 210, -196, fill=DARK, radius=9 * s, width=4)
    for k in range(3):
        wx = -188 + k * 128
        pen.line([(x + (wx + 124) * s, y - 196 * s), (x + (wx + 124) * s, y - 60 * s)], INK, 3, round_=False)
        for j in range(2):
            B(wx + 6 + j * 58, -182, wx + 56 + j * 58, -128, fill=SKY, radius=5 * s, width=3)
        B(wx + 6, -118, wx + 114, -70, fill=mix(TOOL, WOOD, .25), width=2)
    B(-206, -60, 206, -44, fill=INK, outline=None)
    B(-226, -60, -206, -46, fill=DARK, width=3)
    B(206, -60, 226, -46, fill=DARK, width=3)
    if wheels:
        for wx in (-122, 122):
            wheel(pen, x + wx * s, y - 34 * s, 34 * s, dist / (34 * s))


def track(pen, y=820, x0=-100, x1=2020, shift=0.0):
    x = x0 - (shift % 96)
    while x < x1:
        pen.rect((x, y + 12, x + 46, y + 32), fill=WOOD, width=3)
        x += 96
    pen.rect((x0, y, x1, y + 13), fill=DARK, width=3)


def pipe_side(pen, y=838, x0=-100, x1=2020, shift=0.0):
    pen.rect((x0, y, x1, y + 84), fill=DARK, width=5)
    pen.rect((x0, y + 14, x1, y + 26), fill=mix(DARK, SHINE, .45), outline=None)
    pen.rect((x0, y - 8, x1, y + 6), fill=LEATHER, width=3)
    x = x0 - shift % 260
    while x < x1:
        pen.rect((x, y - 4, x + 20, y + 92), fill=mix(DARK, INK, .5), width=3)
        x += 260


def locomotive(pen, x, y, s=1.0, color=MUT):
    def B(x0, y0, x1, y1, r=0):
        pen.rect((x + x0 * s, y + y0 * s, x + x1 * s, y + y1 * s), fill=mix(BG, color, .18), outline=color, width=6, radius=r * s)
    B(-80, -160, 150, -62, 40)
    B(-150, -205, -70, -62)
    B(96, -232, 130, -158)
    B(20, -186, 56, -158)
    B(-160, -66, 175, -48)
    for k, r in ((-105, 50), (10, 34), (110, 34)):
        pen.circle((x + k * s, y - r * s), r * s, fill=mix(BG, color, .18), outline=color, width=6)


def s0(sc, im):
    if sc.t < sc.at(0, .5):
        pen = Pen(im)
        d = sc.t * 130
        scenery(pen, sc, 840, d)
        track(pen, 808, shift=d)
        locomotive(pen, 1290, 808, 1.45)
        carriage(pen, 640, 808, d, 1.45)
        pen.tag((300, 320), 'THE 1840s', sc.u(0, .03), INK, 44)
        pen.cross((1290, 650), 170, sc.u(0, .24, .8), width=16)
        pen.tag((1290, 400), 'NO ENGINE ON THE TRAIN', sc.u(0, .28), RED, 40)
        return
    if sc.t < sc.at(1):
        archive(Pen(im), sc, 'open', (420, 262, 1500, 880), sc.at(0, .5))
        return
    if sc.t < sc.at(2):
        a = sc.at(1)
        pen = Pen(im, lerp(1.0, 1.25, ease((sc.t - a) / 2.6)), (900, 800), (900, 740))
        d = (sc.t - a) * 150
        scenery(pen, sc, 780, d)
        pipe_side(pen, 800, shift=d)
        track(pen, 762, shift=d)
        carriage(pen, 760, 762, d, 1.4)
        pen.leader((1500, 480), (1310, 850), 'PIPE BETWEEN THE RAILS', sc.u(1, .08), RED, 38)
        v = sc.u(1, .5, .6)
        for k in range(7):
            xx = -40 + k * 100 + (sc.t * 190) % 100
            if xx < 700:
                pen.arrow((xx, 850), (xx + 70, 850), WHITE, 10, v, 26)
        pen.tag((480, 950), 'AIR DOES THE WORK', sc.u(1, .55), TEAL, 38)
        return
    pen = view(im, sc, sc.at(2), sc.dur, 1.0, 1.1, (1100, 680), (1100, 680))
    pen.rect((-100, 200, 2100, 1100), fill=SEA, outline=None)
    land = [(1240, 200), (1290, 300), (1190, 350), (980, 330), (800, 360), (690, 430), (660, 500), (760, 570), (900, 610), (1050, 650),
            (1190, 690), (1330, 750), (1350, 800), (1290, 860), (1300, 960), (1340, 1100), (-100, 1100), (-100, 200)]
    pen.poly(land, fill=(226, 217, 192), width=6)
    for (x0, y0, r) in ((420, 850, 90), (610, 900, 70), (830, 880, 80), (1010, 850, 60)):  # Dublin mountains
        for j in range(4):
            pen.line([(x0 - r + j * r * .5, y0 + 18), (x0 - r * .75 + j * r * .5, y0 - 14), (x0 - r * .5 + j * r * .5, y0 + 18)], MUT, 4)
    pen.text((1560, 420), 'Irish Sea', 'serif', 50, TEAL)
    pen.text((980, 460), 'Dublin Bay', 'serif', 36, TEAL)
    line1 = [(590, 540), (700, 600), (860, 650), (1020, 685)]
    line2 = [(1020, 685), (1120, 725), (1215, 770), (1275, 812)]
    pen.line(part(line1, sc.u(2, .02, 1.0)), INK, 10)
    pen.line(part(line2, sc.u(2, .5, 1.0)), RED, 18)
    for p, name, at, v in (((590, 540), 'DUBLIN', (400, 520), sc.u(2, .05)), ((1020, 685), 'KINGSTOWN', (900, 750), sc.u(2, .35)),
                           ((1275, 812), 'DALKEY', (1520, 830), sc.u(2, .55))):
        if v > 0:
            pen.circle(p, 16, fill=WHITE, width=6)
            pen.tag(at, name, v, INK, 38)
    pen.tag((1520, 910), 'UPHILL, PUSHED BY AIR', sc.u(2, .68), RED, 32)


def view(im, sc, a, b, z0, z1, focus, at=(960, 690)):
    k = ease((sc.t - a) / max(.1, b - a))
    return Pen(im, lerp(z0, z1, k), focus, at)


def engine_house(pen, sc, x, y):
    """After the Italianate South Devon houses: stone walls, tower chimney, engine seen through the arch."""
    pen.rect((x + 262, y - 560, x + 352, y), fill=BRICK, width=5)
    pen.rect((x + 250, y - 582, x + 364, y - 552), fill=mix(BRICK, INK, .25), width=4)
    for k in range(6):
        v = ((sc.t * .4) + k / 6) % 1
        pen.circle((x + 307 + 120 * v, y - 600 - 60 * v), 14 + 34 * v, fill=(140, 142, 140, int(190 * (1 - v))), outline=None)
    pen.rect((x, y - 330, x + 300, y), fill=mix(BRICK, TOOL, .15), width=5)
    pen.poly([(x - 18, y - 326), (x + 150, y - 420), (x + 318, y - 326)], fill=DARK, width=5)
    for r in range(6):
        for c in range(5):
            xx, yy = x + 8 + c * 60 + (r % 2) * 28, y - 312 + r * 52
            if xx < x + 270:
                pen.line([(xx, yy), (xx + 26, yy)], mix(BRICK, INK, .3), 3, round_=False)
    pen.rect((x + 30, y - 262, x + 270, y - 20), fill=SKY, radius=26, width=5)
    a = sc.t * 3.4
    c = (x + 192, y - 104)
    pen.circle(c, 66, width=10)
    for k in range(3):
        q = a + k * math.pi / 3
        pen.line([(c[0] - 62 * math.cos(q), c[1] - 62 * math.sin(q)), (c[0] + 62 * math.cos(q), c[1] + 62 * math.sin(q))], INK, 4, round_=False)
    pin = (c[0] + 36 * math.cos(a), c[1] + 36 * math.sin(a))
    tilt = 30 * math.sin(a)
    pen.rect((x + 58, y - 128, x + 112, y - 28), fill=METAL, width=4)
    pen.line([(x + 85, y - 212 - tilt), (x + 85, y - 128)], INK, 6)
    pen.line([(x + 85, y - 212 - tilt), (x + 192, y - 212 + tilt)], INK, 15)
    pen.line([(x + 192, y - 212 + tilt), pin], DARK, 8)
    pen.circle((x + 138, y - 212), 9, fill=RED, width=3)


def s1(sc, im):
    if sc.t < sc.at(1):
        archive(Pen(im), sc, 'house', (420, 262, 1500, 880), 0, 1)
        return
    pen = Pen(im)
    x = 420.0
    if sc.t > sc.at(3):
        x = 420 + 640 * ease((sc.t - sc.at(3, .02)) / (sc.dur - sc.at(3, .02)))
    y = 730
    scenery(pen, sc, y + 12, 0)
    engine_house(pen, sc, 1500, y + 176)
    px0, px1, py0, py1 = -40, 1500, y + 34, y + 172
    pen.rect((px0, py0, px1, py1), fill=WHITE, width=13)
    pen.rect((px0, py0 - 8, px1, py0 + 5), fill=LEATHER, width=3)
    xp = x + 170  # the piston runs ahead of the arm
    emptied = sc.u(1, .25, 2.4)
    for k in range(190):
        ax = px0 + 20 + (k * 97.3) % (px1 - px0 - 40)
        ay = py0 + 24 + (k * 41.7) % (py1 - py0 - 48)
        if ax > xp:
            if (k % 10) / 10 < .85 * emptied:
                continue
            ax = xp + 34 + (ax - xp - 34 + sc.t * 130 * emptied) % max(30, px1 - xp - 60)
        pen.circle((ax + 3 * math.sin(sc.t * 5 + k), ay + 3 * math.cos(sc.t * 4 + k)), 8, fill=TEAL, outline=None)
    pen.line([(x, py0 + 70), (xp, py0 + 70)], INK, 15)
    pen.line([(x, py0 + 70), (x, y - 50)], INK, 18)
    pen.rect((xp - 24, py0 + 10, xp + 24, py1 - 10), fill=INK, radius=8, outline=None)
    pen.rect((-40, y - 6, 1500, y + 8), fill=DARK, width=3)
    carriage(pen, x, y - 6, x, 1.2)
    if sc.t < sc.at(2):
        for k in range(3):
            xx = 1290 + (sc.t * 120 + k * 60) % 180
            pen.arrow((xx - 56, py0 + 70), (xx, py0 + 70), RED, 10, sc.u(1, .2), 28)
        pen.leader((1250, 340), (1590, 640), 'STEAM ENGINE HOUSE', sc.u(1, .04), INK, 34)
        pen.tag((1080, 955), 'AIR PUMPED OUT AHEAD OF THE TRAIN', sc.u(1, .45), RED, 32)
    else:
        pen.tag((min(1370, max(1080, xp + 180)), 955), 'PARTIAL VACUUM', sc.u(2, 0), RED, 34)
        pen.tag((220, 955), 'ORDINARY AIR', sc.u(2, .1), TEAL, 34)
        for k in range(3):
            ay = py0 + 32 + k * 38
            a = max(px0 + 20, xp - 250 + (sc.t * 100 + k * 30) % 60)
            pen.arrow((a, ay), (xp - 36, ay), RED, 11, sc.u(2, .3, .7), 28)
        pen.leader((420, 340), (xp - 120, py0 + 32), 'ATMOSPHERIC PRESSURE PUSHES', sc.u(2, .4), RED, 34)
        if sc.t > sc.at(3):
            pen.tag((1130, 340), 'INTO THE EMPTIED PIPE', sc.u(3, .15), INK, 34)


def cross_section(pen, sc, cx=700, cy=800, arm=True, flap=0.0, car=True, piston=True, ground=True):
    """End view: pipe sunk between broad gauge rails on timber baulks; the arm bends past the flap."""
    R = 150
    if ground:
        pen.rect((-600, cy + 30, 2600, 1300), fill=EARTH, outline=None)
        for k in range(90):
            xx, yy = -500 + (k * 211.3) % 3000, cy + 50 + (k * 71.9) % 300
            pen.ellipse((xx, yy, xx + 24 + k % 13, yy + 14 + k % 7), fill=mix(EARTH, WOOD, .3), outline=None)
        pen.line([(-600, cy + 30), (2600, cy + 30)], INK, 4, round_=False)
    pen.rect((cx - 560, cy + 150, cx + 560, cy + 196), fill=WOOD, width=5)
    for sx in (-1, 1):
        rx = cx + sx * 400
        pen.rect((rx - 58, cy + 14, rx + 58, cy + 150), fill=mix(WOOD, TOOL, .2), width=5)
        pen.poly([(rx - 44, cy + 14), (rx + 44, cy + 14), (rx + 44, cy + 2), (rx + 20, cy - 4), (rx + 20, cy - 44), (rx - 20, cy - 44),
                  (rx - 20, cy - 4), (rx - 44, cy + 2)], fill=DARK, width=4)
    if car:
        pen.rect((cx - 440, cy - 214, cx + 440, cy - 194), fill=METAL, width=4)  # axle, some way behind
        for sx in (-1, 1):
            rx = cx + sx * 400
            pen.rect((rx - 26, cy - 364, rx + 26, cy - 46), fill=METAL, radius=10, width=5)
            pen.rect((rx - sx * 26 - 9, cy - 370, rx - sx * 26 + 9, cy - 28), fill=mix(METAL, DARK, .5), radius=6, width=4)
        pen.rect((cx - 470, cy - 330, cx + 470, cy - 290), fill=INK, outline=None, radius=6)
        pen.rect((cx - 430, cy - 640, cx + 430, cy - 330), fill=TOOL, radius=10, width=5)
        for sx in (-1, 1):
            pen.rect((cx + sx * 215 - 130, cy - 530, cx + sx * 215 + 130, cy - 400), fill=SKY, radius=8, width=4)
    pen.circle((cx, cy), R, fill=DARK, width=6)
    pen.circle((cx, cy), R - 26, fill=WHITE, width=5)
    if piston:
        pen.circle((cx, cy), R - 34, fill=METAL, width=5)
        pen.circle((cx, cy), R - 52, outline=DARK, width=4)
    pen.rect((cx - 24, cy - R - 10, cx + 24, cy - R + 40), fill=WHITE, outline=None)
    for sx in (-1, 1):
        pen.rect((cx + sx * 33 - 9, cy - R - 26, cx + sx * 33 + 9, cy - R + 34), fill=DARK, width=4)
    hinge = (cx - 62, cy - R - 32)
    if arm:
        pen.circle((cx, cy), 32, fill=INK, outline=None)
        pen.line([(cx, cy), (cx, cy - R - 26), (cx + 34, cy - R - 74), (cx + 34, cy - 292)], INK, 24)
    ang = -math.radians(74) * flap
    end = (hinge[0] + 122 * math.cos(ang), hinge[1] + 122 * math.sin(ang))
    pen.line([hinge, end], INK, 28)
    pen.line([hinge, end], LEATHER, 20)
    pen.rect((hinge[0] - 26, hinge[1] - 16, hinge[0] + 14, hinge[1] + 22), fill=METAL, width=4)
    pen.circle((hinge[0] - 6, hinge[1] + 2), 6, fill=INK, outline=None)
    return hinge, end


def s2(sc, im):
    if sc.t < sc.at(1):
        pen = view(im, sc, sc.at(0, .4), sc.at(0, .7), 1.9, 1.0, (700, 760), (700, 740))
        cross_section(pen, sc, flap=.62, car=sc.t > sc.at(0, .3))
        pen.leader((1540, 760), (770, 800), 'PISTON INSIDE THE PIPE', sc.u(0, .1), RED, 38)
        pen.leader((1540, 400), (1100, 320), 'CARRIAGE ABOVE', sc.u(0, .62), TEAL, 38)
        return
    if sc.t < sc.at(2):
        pen = Pen(im, 1.0, (700, 760), (700, 740))
        cross_section(pen, sc, flap=.62)
        v = sc.u(1, .05, .8)
        k = .5 + .5 * math.sin(sc.t * 7)
        pen.line(part([(700, 800), (700, 624), (734, 576), (734, 508)], v), mix(RED, GOLD, k * .4), 18)
        pen.leader((1540, 560), (734, 545), 'FLAT IRON ARM', sc.u(1, .15), RED, 44)
        pen.leader((1540, 760), (1130, 790), 'BROAD GAUGE RAIL', sc.u(1, .45), INK, 30)
        pen.leader((1540, 900), (835, 850), 'CAST IRON PIPE', sc.u(1, .65), INK, 30)
        return
    if sc.t < sc.at(2, .42):
        pen = view(im, sc, sc.at(2), sc.at(2, .35), 1.6, 3.2, (700, 640), (820, 640))
        cross_section(pen, sc, flap=.62)
        pen.leader((1500, 760), (724, 650), 'THE SLOT', sc.u(2, .06), RED, 48)
        return
    # plan view: rails, sleepers and the slot along the whole pipe
    pen = Pen(im)
    pen.rect((-40, 200, 1960, 1100), fill=EARTH, outline=None)
    k = (sc.t - sc.at(2, .42)) / (sc.dur - sc.at(2, .42))
    for x in range(20, 1920, 190):
        pen.rect((x, 330, x + 74, 910), fill=WOOD, width=4)
    for y in (380, 830):
        pen.rect((-40, y, 1960, y + 34), fill=DARK, width=4)
        pen.rect((-40, y + 10, 1960, y + 20), fill=mix(DARK, SHINE, .5), outline=None)
    pen.rect((-40, 520, 1960, 730), fill=DARK, width=6)
    pen.rect((-40, 548, 1960, 566), fill=mix(DARK, SHINE, .4), outline=None)
    for x in range(110, 1920, 380):
        pen.rect((x, 508, x + 26, 742), fill=mix(DARK, INK, .5), width=4)
    pen.rect((-40, 610, 1960, 642), fill=INK, outline=None)
    x = lerp(120, 1500, k)
    pen.rect((x - 230, 420, x + 230, 830), fill=None, outline=WHITE, width=6, radius=12)
    pen.rect((x - 50, 606, x + 50, 646), fill=METAL, width=4)
    pen.tag((960, 290), 'SEEN FROM ABOVE', sc.u(2, .44), INK, 34)
    v = sc.u(2, .55, 1.2)
    pen.line([(0, 626), (1920 * ease(v), 626)], RED, 8, round_=False)
    pen.tag((960, 955), 'ONE SLOT, OPEN ALONG THE WHOLE LINE', sc.u(2, .66), RED, 38)


def valve_side(pen, sc, x, y=690, detail=True):
    """Lengthwise cut, train moving right. Piston leads; the flap opens only behind it, where the air already is."""
    pen.rect((-100, y - 20, 2050, 1300), fill=EARTH, outline=None)
    pen.rect((-100, y, 2050, y + 230), fill=DARK, width=6)
    pen.rect((-100, y + 34, 2050, y + 200), fill=WHITE, width=4)

    def lift(px):
        dx = px - x
        return 84 * math.exp(-(dx / (150 if dx >= 0 else 135)) ** 2)
    xp = x + 420
    for k in range(120):  # air fills the pipe behind the piston only
        ax, ay = -60 + (k * .754878 + .05 * (math.sin(k * 127.1) * 43758.5 % 1)) % 1 * 2080, y + 54 + (k * .56984 + .1 * (math.sin(k * 311.7) * 43758.5 % 1)) % 1 * 126
        if ax < xp - 40 or k % 9 == 0:
            pen.circle((ax + 3 * math.sin(sc.t * 5 + k), ay + 3 * math.cos(sc.t * 4 + k)), 7, fill=TEAL, outline=None)
    # internal frame: piston, connecting rod, lifting rollers, arm
    pen.line([(x - 60, y + 118), (xp, y + 118)], INK, 20)
    pen.rect((xp - 28, y + 42, xp + 28, y + 192), fill=INK, radius=10, outline=None)
    top = y - 250
    pen.line([(x, y + 118), (x, top)], INK, 26)
    for dx, r in ((62, 28), (140, 22)):
        ry = y - 16 - lift(x + dx) + r + 14
        pen.line([(x + dx, y + 118), (x + dx, ry)], DARK, 10)
        wheel(pen, x + dx, ry, r, x / r)
    pts = [(px, y - 16 - lift(px)) for px in range(-100, 2060, 12)]
    pen.line(pts, INK, 30, round_=False)
    pen.line(pts, LEATHER, 22, round_=False)
    # carriage frame with the closing roller
    ry = y - 16 - lift(x - 300) - 50
    pen.line([(x - 300, top), (x - 300, ry)], DARK, 14)
    wheel(pen, x - 300, ry, 38, -x / 38)
    pen.rect((x - 470, top - 34, x + 470, top + 10), fill=INK, outline=None, radius=6)
    pen.rect((x - 440, top - 400, x + 440, top - 34), fill=TOOL, width=5)
    return lift, xp, ry


def s3(sc, im):
    if sc.t < sc.at(1):
        pen = view(im, sc, sc.at(0), sc.at(0, .7), 1.6, 2.5, (700, 660), (860, 640))
        cross_section(pen, sc, car=False, flap=.62)
        pen.circle((700, 640), 62 + 5 * math.sin(sc.t * 7), outline=RED, width=5)
        for k in range(8):
            v = (sc.t * .8 + k / 8) % 1
            pen.circle((lerp(880, 706, v), lerp(520 + (k % 3) * 30, 690, v)), 7, fill=TEAL, outline=None)
        pen.tag((1500, 420), 'AIR WANTS TO GET IN', sc.u(0, .3), RED, 40)
        return
    if sc.t < sc.at(2):
        k = min(1, max(0, (sc.t - sc.at(1, .1)) / 2.0))
        pen = Pen(im, 1.35, (700, 760), (560, 720))
        cross_section(pen, sc, car=False, arm=False, piston=False, flap=.62 * (1 - ease(k * 1.5)))
        pen.leader((330, 340), (690, 625), 'LEATHER FLAP', sc.u(1, 0), RED, 42)
        archive(Pen(im), sc, 'valve', (1190, 280, 1720, 860), sc.at(1, .22))
        return
    u = (sc.t - sc.at(2)) / (sc.dur - sc.at(2))
    x = lerp(420, 1180, u)
    pen = Pen(im, 1.0, (960, 640), (960, 660))
    lift, xp, ry = valve_side(pen, sc, x)
    if u < .5:
        pen.leader((min(1560, x + 620), 560), (x + 150, 712 - lift(x + 140) + 0), 'ROLLERS LIFT THE FLAP', sc.u(2, .04), RED, 34)
    else:
        pen.leader((max(330, x - 560), 560), (x - 320, ry), 'PRESSED SHUT AGAIN', sc.u(2, .5), RED, 34)
        pen.tag((max(330, x - 560), 630), 'AND SEALED WITH GREASE', sc.u(2, .72), TEAL, 28)
    pen.leader((x + 420, 965), (xp, 860), 'PISTON', sc.u(2, .2), INK, 32)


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
        pen.rect((-200, 470, 2150, 930), fill=DARK, outline=None)
        dry = ease(u * 1.6)
        col = mix(LEATHER, (184, 160, 130), dry)
        pen.rect((-200, 540, 2150, 850), fill=col, width=6)
        for k in range(26):
            pen.line([(-60 + k * 80, 640 + (k * 53) % 190), (-20 + k * 80, 646 + (k * 53) % 190)], mix(col, INK, .25), 4)
        pen.rect((-200, 490, 2150, 566), fill=METAL, width=5)
        for k in range(14):
            c = (30 + k * 145, 528)
            pen.circle(c, 21, fill=mix(METAL, DARK, .5), width=4)
            pen.line([(c[0] - 12, c[1] - 8), (c[0] + 12, c[1] + 8)], INK, 5)
        for k in range(9):
            v = sc.u(0, .25 + k * .07, .5)
            if v > 0:
                x = 260 + k * 175
                zig = [(x, 846), (x + 26, 790), (x - 8, 740), (x + 30, 684), (x + 6, 640 - (k % 2) * 40)]
                pen.line(part(zig, v), INK, 9)
        tear = sc.u(0, .8, .8)
        if tear > 0:
            pen.poly([(1290 - 60 * tear, 850), (1290 + 70 * tear, 850), (1310, 700), (1285, 580)], fill=INK, width=5)
        pen.tag((500, 380), 'DRIED', sc.u(0, .35), RED, 44)
        pen.tag((960, 380), 'CRACKED', sc.u(0, .6), RED, 44)
        pen.tag((1420, 380), 'TORE', sc.u(0, .8), RED, 44)
        return
    if sc.t < sc.at(2):
        u = (sc.t - sc.at(1)) / (sc.at(2) - sc.at(1))
        cross_section(pen, sc, cx=560, car=False, arm=False, piston=False, flap=.22)
        for k in range(16):
            v = (sc.t * .9 + k / 16) % 1
            x = lerp(900, 566, v) + (k % 3 - 1) * 14 * (1 - v)
            y = lerp(400 + (k % 4) * 30, 660, min(1, v * 1.25)) + max(0, v - .8) * 600
            pen.circle((x, y), 9, fill=TEAL, outline=None)
        pen.tag((900, 340), 'AIR LEAKS IN', sc.u(1, .05), TEAL, 36)
        gauge(pen, (1300, 560), lerp(.85, .25, ease(u * 1.5)) + .02 * math.sin(sc.t * 20), sc.u(1, .2))
        v = sc.u(1, .5)
        if v > 0:
            c, a = (1670, 560), sc.t * lerp(4, 11, ease((u - .5) * 2.4))
            pen.circle(c, 110, width=14)
            for k in range(3):
                q = a + k * math.pi / 3
                pen.line([(c[0] - 105 * math.cos(q), c[1] - 105 * math.sin(q)), (c[0] + 105 * math.cos(q), c[1] + 105 * math.sin(q))], INK, 7, round_=False)
            pen.tag((1670, 720), 'ENGINES WORK HARDER', v, RED, 26)
        return
    if sc.t < sc.at(2, .42):
        # the popular story, marked as such
        pen.tag((960, 330), '"RATS ATE THE LEATHER"', sc.u(2, 0, .5), INK, 44)
        bx = 880 + 30 * sc.u(2, 0, 3)
        pen.poly([(bx + 200, 600), (bx + 282, 648), (bx + 196, 668)], fill=MUT, width=5)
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
        v = sc.u(2, .42 + k * .15, .45)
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
        x = lerp(300, 1560, min(1, ease(u * 1.75)))
        scenery(pen, sc, 700, 0)
        track(pen, 668)
        carriage(pen, x, 668, x, 1.15)
        for x, label, v, up in ((300, 'SEPT 1847: AIR TRAINS RUN', sc.u(0, .06), True),
                                (900, 'MAY 1848: LEATHER FAILS', sc.u(0, .2), False),
                                (1600, 'SEPT 1848: ABANDONED', sc.u(0, .34), True)):
            if v > 0:
                pen.line([(x, 690), (x, 830)], INK, 4)
                pen.circle((x, 690), 22, fill=RED if x > 500 else TEAL, width=5)
                pen.tag((min(1560, max(360, x)), 850), label, v, RED if x > 500 else TEAL, 34)
        return
    if sc.t < sc.at(2):
        u = (sc.t - sc.at(1)) / (sc.at(2) - sc.at(1))
        d = (sc.t - sc.at(1)) * 320
        scenery(pen, sc, 780, d)
        pipe_side(pen, 800, shift=d)
        track(pen, 762, shift=d)
        carriage(pen, 960, 762, d, 1.4)
        pen.tag((960, 380), 'THE IDEA WORKED', sc.u(1, .1), TEAL, 48)
        return
    if sc.t < sc.at(2, .5):
        archive(pen, sc, 'closing', (420, 265, 1500, 880), sc.at(2))
        return
    k = (sc.t - sc.at(2, .5)) / (sc.dur - sc.at(2, .5))
    x = lerp(700, 1000, k)
    pen = Pen(im, lerp(1.0, 1.15, ease(k)), (960, 660), (960, 660))
    valve_side(pen, sc, x)
    pen.tag((960, 960), 'ONE STRIP OF LEATHER', sc.u(2, .58), RED, 50)


def draw(i, sc, im):
    (s0, s1, s2, s3, s4, s5)[i](sc, im)


if __name__ == '__main__':
    render('071', 'THE ATMOSPHERIC RAILWAY', HEADS, draw, HERE / 'out' / '071.mp4')
