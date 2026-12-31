"""116: the 3D scenes after the first minute, placed by lta3d/plan-full.json.

    python film2.py OUT scene:u scene:u ...   (preview, u in 0..1)
    python film2.py OUT --shard i n
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
_name = __name__; __name__ = 'base'
exec(open(os.path.join(HERE, 'film.py')).read())
__name__ = _name
PLAN = {p['scene']: p for p in json.load(open(os.path.join(HERE, 'plan-full.json'))) if 'scene' in p and p['scene'] != 'opening'}

# ---------- flat benches for stitch diagrams, far from the machine ----------
BQ = empty('bench', None, (-60, 0, 0))
box(30, .4, 16, brick, (0, 6, 3), BQ); box(30, 7, .6, table_w, (0, 2, -3.2), BQ, bev=.06)
CHAIN = empty('chain', BQ); box(16, .25, 2.6, linen, (0, .35, 0), CHAIN, bev=.08)
NL, D = 9, 1.25
loops = [Thread(red, .085, CHAIN, twist=18) for _ in range(NL)]
tail = Thread(red, .085, CHAIN, twist=18)
def chain(n, pulled=0.0):
    """n closed loops from the left; `pulled` 0..1 lifts the free end as loops come undone."""
    x0 = -NL * D / 2
    for k, th in enumerate(loops):
        if k >= n: th.set(None); continue
        x = x0 + k * D
        th.set([(x, 0, .03), (x + .35 * D, 0, .42), (x + D, 0, .48), (x + 1.22 * D, -.04, 0), (x + D, 0, -.48), (x + .35 * D, 0, -.42), (x + .03, -.02, -.04)])
    x = x0 + n * D
    tail.set([(x + .03, -.02, 0), (x + .5, -.1, .15 + .8 * pulled), (x + .8 + pulled, -.2, .9 + 1.4 * pulled), (x + 1.2 + 2 * pulled, -.2, 1.6 + 1.6 * pulled)])

TEN = empty('tension', BQ)
box(16, .3, .55, linen, (0, .45, .29), TEN, bev=.04); box(16, .3, .55, denim, (0, .45, -.29), TEN, bev=.04)
tr = Thread(red, .085, TEN, twist=18); tb = Thread(teal, .085, TEN, twist=18)
def tension(h, sag=0.0):
    """h: height of the lock (0 middle, .7 on top, -.7 underneath); sag: loose loops below"""
    r, b = [], []
    for k in range(-5, 6):
        x = k * 1.3
        r += [(x - .65, 0, .66), (x - .16, 0, .64), (x - .07, 0, h + .1), (x, 0, h - .09 - sag), (x + .07, 0, h + .1), (x + .16, 0, .64)]
        b += [(x - .65, -.02, -.66), (x - .2, -.02, -.66 - sag * .4), (x - .09, -.06, h - .06 - sag), (x, -.08, h + .07 - sag), (x + .09, -.06, h - .06 - sag), (x + .2, -.02, -.66 - sag * .4)]
    tr.set(r); tb.set(b)
BL = [area((-65, -6, 5), (-60, 0, 0), 700, (1, .86, .66), 3), area((-54, -7, 1), (-60, 0, 0), 250, (.8, .87, 1), 4), area((-60, -26, 8), (-60, 0, 0), 1200, (1, .96, .9), 14)]
def bench(which):
    show(BQ, which is not None); show(CHAIN, which == 'chain'); show(TEN, which == 'tension')
    for o in BL: o.hide_render = which is None
def bcam(x, z, dist, yaw=0.0, fstop=.8, lens=70):
    look((-60 + x + dist * math.sin(yaw), -dist * math.cos(yaw), z + dist * .06), (-60 + x, 0, z), fstop, lens)
# the scarf: a shallow hollow above the eye
scarf = box(.11, .03, .5, dsteel, (0, -.085, .88), needle, bev=.012)

PLATES = [o for o in M.children if o.type == 'MESH' and o.data.materials and o.data.materials[0] == chrome and max(v.co.z for v in o.data.vertices) <= 0.001]
def reset():
    for o in PLATES: o.hide_render = False
    LAB.clear(); wheel.rotation_euler = (0, 0, 0); demo.set(None)
    for o, h in zip(front, front_home): o.location = h
    show(CMP, False); cmp_light(False); bench(None)
    closeup(True); show(M, True); show(BOB, True); show(needle, True); show(lever, True)
    for o in PLATES: o.hide_render = False
    needle.rotation_euler = (0, 0, 0)
def off_machine():
    closeup(False); show(M, False)
def lab(text, t, a, b, at, anchor=None, red_=False, big=False): label(text, a, b, t, at, anchor, red_, big)

def chain_build(t, d):
    off_machine(); bench('chain')
    n = min(7, int(keys(t, [[0, 1], [d - 1.5, 7.99]]))); chain(n)
    bcam(keys(t, [[0, -4.2], [d, -1.0]]), .2, keys(t, [[0, 10], [d, 14]]), -.08)
    lab('ONE THREAD', t, .4, 4.0, (.08, .14)); lab('CHAIN STITCH', t, d - 3.0, d, (.40, .80), None, True)
def chain_unravel(t, d):
    off_machine(); bench('chain')
    u = clamp((t - 3.0) / (d - 9.0)); left = 8 - int(u * 8)
    chain(max(left, 0), ss(2.0, 3.5, t) * (.4 + .6 * abs(math.sin(u * 8 * math.pi))))
    if t > d - 5.5: chain(0, 1.0); tail.set(None); tension(0); bench('tension'); bcam(0, 0, 13, keys(t, [[d - 5.5, -.12], [d, .05]]))
    else: bcam(keys(t, [[0, 1.0], [d - 5.5, -2.5]]), .5, keys(t, [[0, 13], [d - 5.5, 16]]), .07)
    lab('PULL THE END', t, 2.2, 7.0, (.66, .12), None, True); lab('A SECOND THREAD', t, d - 4.5, d - .3, (.38, .84))
def lockstitch(t, d):
    c = keys(t, [[0, 0], [5, 0.3], [14, 1.0], [d, 3.0]]); p = c % 1 if c < 3 else .999
    mech(p, count=4 + int(c))
    cam_at(t, [(0, *near(.1, .2, 8.0, -.18, .10)), (7, *near(.1, -1.4, 8.6, .12, .07)), (14, *near(-.3, -.6, 9.0, -.06, .09)),
               (19, *near(-1.6, .25, 4.6, .10, .06)), (27, *near(-2.6, .25, 4.2, -.28, .08)), (d, *near(-2.0, -.2, 8.4, -.10, .10))], .4, 70)
    lab('LOCKSTITCH', t, 6.0, 9.5, (.64, .80), None, True)
    lab('TOP THREAD', t, 15.0, 21.0, (.08, .18), W3(-1.2, .58, .14)); lab('BOTTOM THREAD', t, 18.0, 24.0, (.08, .82), W3(-1.8, -.07, .14))
    lab('ONE LOCK PER HOLE', t, 27.5, 32.0, (.60, .78), W3(-2.3, .25, .14), True)
def rotary_hook(t, d):
    p = keys(t, [[0, .02], [4, .30], [9, .37], [13, .42], [15, .46], [22, .66], [27, .84], [d, .999]]); mech(p)
    cam_at(t, [(0, *near(.3, .0, 8.2, .16, .09)), (6, *near(.3, -1.1, 4.8, -.40, .05)), (13, *near(.3, -1.4, 4.2, -.22, .05)),
               (17, *near(0, -2.4, 6.4, .30, .08)), (24, *near(0, -2.3, 6.8, -.30, .10)), (d, *near(-.5, -.5, 8.4, .08, .10))], .3, 72)
    lab('NEEDLE GOES DOWN', t, 1.0, 4.2, (.66, .24), W3(.1, needleY(p) + 1.4)); lab('SMALL LOOP', t, 6.0, 10.0, (.68, .58), W3(.5, -1.38), True)
    lab('ROTARY HOOK', t, 12.0, 17.0, (.70, .70), W3(math.cos(hookAng(p)) * 1.45, -2.75 + math.sin(hookAng(p)) * 1.45))
    lab('AROUND THE BOBBIN', t, 19.0, 25.0, (.08, .74), W3(-.3, -2.6, .3))
def scene_tension(t, d):
    off_machine(); bench('tension')
    h = keys(t, [[0, .6], [2.0, .6], [3.5, -.6], [5.0, -.6], [6.5, .3], [8.0, 0], [13.6, 0], [14.8, .66], [17.6, .66], [19.0, -.66], [d, -.66]])
    tension(h, keys(t, [[18.0, 0], [20.5, .85], [d, 1.0]]))
    bcam(keys(t, [[0, -1.3], [d, 1.3]]), -.1, keys(t, [[0, 11], [8, 9], [d, 11]]), keys(t, [[0, -.14], [d, .14]]))
    lab('ON TOP?', t, 2.0, 3.8, (.68, .14)); lab('UNDERNEATH?', t, 3.9, 5.8, (.68, .84))
    lab('IN THE MIDDLE', t, 8.2, 12.5, (.37, .84), None, True)
    lab('TOO TIGHT ON TOP', t, 14.2, 17.8, (.08, .14)); lab('TOO LOOSE: LOOPS UNDER', t, 18.6, d - .3, (.08, .84), None, True)
def timing_needle(t, d):
    u = t / d
    if u < .26:                                    # early, late, on time
        p = keys(u, [[0, .42], [.06, .335], [.10, .335], [.16, .56], [.20, .56], [.26, .42]]); mech(p)
        cam_at(t, [(0, *near(.3, -1.3, 5.4, -.22, .05)), (.26 * d, *near(.3, -1.3, 4.6, .10, .05))], .3, 72)
        lab('TOO EARLY', t, .06 * d, .12 * d, (.70, .30), None, True); lab('TOO LATE', t, .15 * d, .21 * d, (.70, .30), None, True)
    elif u < .72:                                  # groove and scarf, seen close
        mech(0.0, count=4, loop=False, bottom=False); top_t.set(None); bot_t.set(None); show(BOB, False); needle.location = (0, 0, .9)
        cam_at(t, [(.26 * d, *near(.0, 2.4, 8.4, .30, .04)), (.45 * d, *near(.02, 1.75, 4.0, .12, .03)), (.72 * d, *near(.02, 1.85, 3.6, -.45, .04))], .35, 80)
        lab('LONG GROOVE', t, .32 * d, .50 * d, (.68, .22), W3(.0, 2.9, .12)); lab('SCARF', t, .50 * d, .70 * d, (.66, .46), W3(.0, 1.78, .14), True)
        lab('EYE', t, .34 * d, .70 * d, (.24, .70), W3(.0, 1.32, .12))
    else:                                          # fitted the wrong way round: the hook slides past
        p = keys(u, [[.72, .30], [.80, .418], [.94, .70], [1, .999]]); mech(p, loop=False); needle.rotation_euler = (0, 0, math.pi)
        cam_at(t, [(.72 * d, *near(.2, -1.1, 5.0, -.20, .05)), (d, *near(.0, -1.9, 7.0, .16, .08))], .35, 72)
        lab('NEEDLE BACKWARDS', t, .74 * d, .86 * d, (.08, .18)); lab('NO STITCH', t, .86 * d, d - .2, (.66, .76), None, True)
def feed(t, c):
    """one feed tooth cycle per unit of c: up, forward, down, back"""
    f = c % 1
    dogs.scale = (1, 1, 1)
    dogs.location = (keys(f, [[0, .28], [.25, .28], [.5, -.28], [.75, -.28], [1, .28]]), -.64, keys(f, [[0, -.14], [.25, .11], [.5, .11], [.75, -.14], [1, -.14]]))
    return f
def feed_dogs(t, d):
    for o in PLATES: o.hide_render = True
    mech(.0, count=6, loop=False); show(needle, False); show(lever, False); top_t.set(None); bot_t.set(None); show(BOB, False)
    f = feed(t, keys(t, [[0, 0], [5.5, 1.0], [d, 4.0]]))
    cam_at(t, [(0, *near(-1.0, .0, 7.6, .05, .16)), (6, *near(-1.5, -.1, 4.6, -.18, .10)), (d, *near(-1.4, -.1, 5.4, .14, .12))], .5, 72)
    lab('FEED DOGS', t, 1.0, 5.0, (.10, .80), W3(-1.5, -.3, -.55 / 3))
    if t > 5.5:
        word = ['UP', 'FORWARD', 'DOWN', 'BACK'][int(f * 4) % 4]
        LAB.append(dict(text=word, at=(.44, .14), anchor=None, red=True, alpha=1.0, big=True))
def feed_order(t, d):
    c = keys(t, [[0, 0], [3, .05], [5, .30], [7, .55], [9, .80], [13, .98], [d, 2.98]]); p = c % 1
    mech(p, count=5)
    if p >= .84: feed(t, .02 + (p - .84) / .16 * .7)
    cam_at(t, [(0, *near(-.5, -.3, 9.4, -.10, .10)), (8, *near(-.4, -.6, 9.0, .14, .08)), (d, *near(-1.2, .0, 6.4, -.14, .10))], .45, 70)
    lab('1  NEEDLE DOWN', t, 2.8, 4.8, (.08, .14)); lab('2  HOOK TAKES LOOP', t, 4.8, 6.8, (.08, .14)); lab('3  PULL TIGHT', t, 6.8, 8.8, (.08, .14))
    lab('4  CLOTH MOVES', t, 8.8, 12.8, (.08, .14), None, True)
def ending(t, d):
    if t < 12:
        c = keys(t, [[0, 0], [12, 5.999]]); mech(c % 1, count=2 + int(c))
        cam_at(t, [(0, *near(.2, -1.4, 8.6, .18, .08)), (12, *near(-1.2, -.3, 8.8, -.14, .10))], .45, 70)
    else:
        off_machine(); spin = (t - 12) * 8; wheel.rotation_euler = (spin, 0, 0)
        nbar.location.z = 1.75 + .22 * math.sin(spin * 2); pbar.location.z = 1.35
        ext_thread.set([(.6, -.4, 5.7), (-1.5, -.6, 5.1), (-3.7, -.82, 3.95), (-3.95, -.8, 2.9 + .15 * math.sin(spin * 2)), (-3.75, -.7, 2.0), (-4.1, -.2, .95 + .2 * math.sin(spin * 2)), (-4.1, -.05, .2)], .1)
        for i, dd in enumerate(dash): dd.location.x = -4.3 - ((i * .22 + spin * .09) % 2.4)
        cam_at(t, [(12, (-7.0, -11.0, 3.4), (-3.2, 0, .8)), (20, (-6.5, -18.0, 6.4), (-.6, 0, 1.6)), (d, (6.0, -18.0, 6.0), (-.2, 0, 1.8))], .7, 58)

def bite(t, d, n=1):
    """a machine at work while its recording plays"""
    off_machine(); spin = t * 13 + n; wheel.rotation_euler = (spin, 0, 0)
    nbar.location.z = 1.75 + .22 * math.sin(spin * 2); pbar.location.z = 1.35
    ext_thread.set([(.6, -.4, 5.7), (-1.5, -.6, 5.1), (-3.7, -.82, 3.95), (-3.95, -.8, 2.9 + .15 * math.sin(spin * 2)), (-3.75, -.7, 2.0), (-4.1, -.2, .95 + .2 * math.sin(spin * 2)), (-4.1, -.05, .2)], .1)
    for i, dd in enumerate(dash): dd.location.x = -4.3 - ((i * .22 + spin * .09) % 2.4)
    views = [((-6.4, -6.2, 1.9), (-4.1, 0, .6)), ((-2.0, -13.0, 5.0), (-1.5, 0, 1.5)), ((-9.0, -8.0, 4.5), (-3.6, 0, 1.6)),
             ((-4.4, -7.0, .9), (-4.1, 0, .5)), ((1.0, -15.0, 8.0), (-.4, 0, 1.4)), ((-7.5, -7.5, 1.2), (-3.9, 0, 1.2))]
    loc, tgt = views[(n - 1) % 6]
    cam_at(t, [(0, loc, tgt), (d, tuple(a + (b - a) * .12 for a, b in zip(loc, tgt)), tgt)], .6, 62)
    lab('SOUND: A REAL SEWING MACHINE', t, .2, d - .1, (.05, .88))

def draw(name, t):
    p = PLAN[name]; reset()
    if name.startswith('bite'): bite(t, p['end'] - p['start'], int(name[4:]))
    else: globals()['scene_tension' if name == 'tension' else name](t, p['end'] - p['start'])
    fill.hide_render = not (M.children and not needle.hide_render) and name not in ('feed_dogs',)
def render(out, f):
    S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 94
    S.render.filepath = os.path.join(out, 'f%05d.jpg' % f); bpy.ops.render.render(write_still=True)
    json.dump(LAB, open(os.path.join(out, 'f%05d.json' % f), 'w'))

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    setres(int(os.environ.get('PCT', 100)), int(os.environ.get('SAMPLES', 14)))
    frames = [(f, n) for n, p in PLAN.items() for f in range(int(round(p['start'] * FPS)), int(round(p['end'] * FPS)))]
    if sys.argv[2] == '--shard':
        i, n = int(sys.argv[3]), int(sys.argv[4]); todo = frames[i::n]
    else:
        todo = []
        for a in sys.argv[2:]:
            name, u = a.split(':'); p = PLAN[name]
            todo.append((int(round((p['start'] + float(u) * (p['end'] - p['start'])) * FPS)), name))
    for f, name in todo:
        a = time.time(); draw(name, f / FPS - PLAN[name]['start']); render(out, f)
        print('FRAME', f, name, round(time.time() - a, 1), flush=True)
