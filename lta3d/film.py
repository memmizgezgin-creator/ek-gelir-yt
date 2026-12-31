"""116: first 63 seconds. python film.py OUT_DIR FRAME FRAME ...  or  OUT_DIR --shard i n"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'scene.py')).read())
FPS = 24
# The scenes below are written against the first narration; warp.json maps the current narration's clock onto it
# (pairs of [new time, scene time] at every sentence start and end).
WARP = json.load(open(os.path.join(HERE, 'warp.json')))
N = int(WARP[-1][0] * FPS)
def scene_time(t):
    for (a, x), (b, y) in zip(WARP, WARP[1:]):
        if t <= b: return x + (y - x) * (t - a) / max(b - a, 1e-6)
    return WARP[-1][1]
# hand needle next to machine needle, on their own bench far to the side
csteel = mat('csteel', (.78, .79, .81), 1, .36)
CMP = empty('cmp', None, (60, 0, 0))
box(30, .4, 16, brick, (0, 6, 3), CMP); box(30, 7, .6, table_w, (0, 2, -2.9), CMP, bev=.06)
for k, (x, eye, ln) in enumerate(((-1.7, 4.0, 4.6), (1.7, .55, 4.6))):
    g = empty('n%d' % k, CMP, (x, 0, -2.2)); needle_mesh(eye, ln, g, .5)
    for c in g.children:
        if c.type == 'MESH': c.data.materials[0] = csteel
    cyl(.33, .9, chrome, (0, 0, ln + .4), g, bev=.06) if k else None
ct1 = Thread(red, .06, CMP, twist=22); ct2 = Thread(red, .06, CMP, twist=22)
ct1.set([(-4.2, -.1, 2.9), (-2.8, -.2, 2.1), (-1.9, -.22, 1.8), (-1.45, -.2, 1.85), (-1.0, -.1, 1.2), (-.9, -.1, -.6), (-1.2, -.1, -2.4)])
ct2.set([(.2, -.1, 3.1), (.9, -.15, .4), (1.45, -.2, -1.62), (1.95, -.2, -1.68), (2.5, -.1, -.9), (3.2, -.1, .1), (4.2, -.1, .4)])
def cmp_light(on):
    for o in CL: o.hide_render = not on
CL = [area((55, -6, 5), (60, 0, 0), 700, (1, .86, .66), 3), area((66, -7, 1), (60, 0, 0), 250, (.8, .87, 1), 4), area((60, -26, 8), (60, 0, 0), 1500, (1, .96, .9), 14)]
front_home = [o.location.copy() for o in front]
def W3(x, y, zf=.1): return Vector((NX + x * SC, -zf * SC, y * SC))
def cam_at(t, rows, fstop=.35, lens=70):
    """rows: (time, location, target); eased between rows"""
    a = [keys(t, [[r[0], r[1][i]] for r in rows]) for i in range(3)]
    b = [keys(t, [[r[0], r[2][i]] for r in rows]) for i in range(3)]
    look(a, b, fstop, lens)
def near(x, y, dist, yaw=0.0, el=.07):
    """camera on a point of the mechanism, coordinates in mechanism units"""
    tgt = W3(x, y, 0)
    return tuple(tgt + Vector((dist * math.sin(yaw) * math.cos(el), -dist * math.cos(yaw) * math.cos(el), dist * math.sin(el)))), tuple(tgt)
LAB = []
def label(text, a, b, t, at, anchor=None, red_=False, big=False):
    al = ss(a, a + .25, t) * (1 - ss(b - .25, b, t))
    if al <= 0: return
    xy = None
    if anchor is not None:
        bpy.context.view_layer.update()
        v = world_to_camera_view(S, co, anchor); xy = (v.x, 1 - v.y)
    LAB.append(dict(text=text, at=at, anchor=xy, red=red_, alpha=al, big=big))
def frame(t):
    LAB.clear()
    for o, h in zip(front, front_home): o.location = h
    CMP.hide_render = False; show(CMP, False); cmp_light(False)
    closeup(True); show(M, True); show(BOB, True); show(needle, True); show(lever, True); demo.set(None)
    spin = 0; wheel.rotation_euler = (0, 0, 0)
    if t < 6.7:                                    # needle goes in and straight back out
        p = keys(t, [[0, .02], [1.6, .2], [2.6, .30], [3.9, .66], [4.6, .99], [4.61, 0], [5.6, .26], [6.7, .6]])
        mech(min(p, .9), count=0, loop=False, bottom=False); show(BOB, False); bot_t.set(None)
        cam_at(t, [(0, *near(.6, 1.1, 8.0, .22, .12)), (6.7, *near(.1, .8, 7.4, -.16, .07))], .6, 80)
        label('NEEDLE', 1.2, 6.5, t, (.66, .22), W3(.12, needleY(min(p, .9)) + 2.2, .1))
        label('CLOTH', 1.8, 6.5, t, (.74, .40), W3(2.2, .4, .1))
    elif t < 10.1:                                 # the same thing by hand: one tug
        mech(.5, count=0, loop=False, bottom=False); show(BOB, False); show(needle, False); show(lever, False); top_t.set(None); bot_t.set(None)
        hand_demo(clamp((t - 6.9) / 3.0))
        cam_at(t, [(6.7, *near(-.6, -.2, 7.0, .05, .18)), (10.1, *near(-1.2, -.1, 6.4, -.05, .14))], .6, 70)
        label('PULLS STRAIGHT OUT', 8.3, 10.0, t, (.55, .76), W3(1.0, -.5, .2), True)
    elif t < 15.9:                                 # the whole machine
        closeup(False); show(M, False)
        turn = keys(t, [[10.1, 0], [13.7, 14], [14.3, 14.4], [16, 14.4]]); spin = turn
        cam_at(t, [(10.1, (-7.6, -18.5, 7.2), (-.2, 0, 1.7)), (13.7, (-5.5, -16, 5.0), (-.9, 0, 1.5)), (15.9, (-5.0, -9.5, 2.6), (-3.3, 0, .5))], .7, 58)
        label('SO HOW?', 13.95, 15.85, t, (.5, .07), None, True, True)
    elif t < 19.4:                                 # the bed opens in front of the needle
        u = ss(16.0, 17.1, t)
        for o, h in zip(front, front_home): o.hide_render = u >= .999; o.location = h + Vector((0, -2.5 * u, -2.6 * u))
        p = keys(t, [[16, .31], [17.5, .418], [18.2, .418], [19.4, .50]])
        mech(p, loop=t < 17.9)
        cam_at(t, [(15.9, (-4.4, -15.0, 3.6), (-3.0, 0, 1.0)), (17.6, *near(.2, -1.5, 6.6, .06, .06))], .35, 70)
        label('NO LOOP. NO STITCH.', 18.15, 19.35, t, (.60, .72), W3(.1, -1.5), True)
    elif t < 26.0:                                 # two needles
        show(M, False); closeup(False); show(M, False); show(CMP, True); cmp_light(True)
        cam_at(t, [(19.4, (58.8, -23, .9), (59.8, 0, .0)), (22.0, (59.9, -22.5, .7), (60, 0, .0)), (26, (60.8, -20, .3), (60.3, 0, -.2))], .8, 70)
        label('SEWING BY HAND', 19.8, 25.8, t, (.10, .88), Vector((58.3, 0, -2.2)))
        label('SEWING MACHINE', 20.3, 25.8, t, (.72, .88), Vector((61.7, 0, -2.2)))
        label('EYE AT THE TOP', 22.1, 25.8, t, (.07, .20), Vector((58.3, 0, 1.8)))
        label('EYE AT THE POINT', 24.3, 25.8, t, (.72, .68), Vector((61.7, 0, -1.65)), True)
    elif t < 30.2:                                 # eye goes under the cloth
        p = keys(t, [[26, 0], [29.2, .30], [30.2, .31]]); mech(p)
        cam_at(t, [(26, *near(.4, .3, 6.4, .12, .1)), (30.2, *near(.2, -.8, 6.0, .02, .05))], .4, 70)
        label('EYE GOES UNDER', 27.0, 30.0, t, (.66, .74), W3(0, needleY(p) + .42), True)
    elif t < 37.45:                                # the loop
        p = keys(t, [[30.2, .31], [33.2, .338], [34.2, .348], [36.9, .416], [37.45, .418]]); mech(p)
        cam_at(t, [(30.2, *near(.2, -.8, 6.0, .02, .05)), (33.6, *near(.35, -1.2, 4.2, -.55, .05)), (37.45, *near(.4, -1.35, 4.2, -.38, .06))], .25, 75)
        label('THE LOOP', 34.6, 37.3, t, (.68, .60), W3(.6, -1.38, .05), True)
    elif t < 46.0:                                 # hook takes it round the bobbin
        p = keys(t, [[37.45, .418], [39.6, .43], [42.4, .55], [45.0, .66], [46.0, .675]]); mech(p)
        cam_at(t, [(37.45, *near(.3, -1.35, 4.8, -.05, .05)), (40.2, *near(0, -2.3, 7.0, .02, .05)), (43.5, *near(0, -2.2, 6.8, .34, .08)), (46.0, *near(0, -2.0, 7.2, .2, .07))], .35, 70)
        label('HOOK', 37.9, 40.2, t, (.72, .42), W3(math.cos(hookAng(p)) * 1.45, -2.75 + math.sin(hookAng(p)) * 1.45, .1))
        label('LOOP', 40.3, 42.6, t, (.73, .68), W3(*(lambda a: (math.cos(a) * 1.38, -2.75 + math.sin(a) * 1.38, .05))(hookAng(p))), True)
        label('SECOND SPOOL', 43.0, 45.9, t, (.10, .70), W3(-.3, -2.6, .3))
        label('THE BOBBIN', 46.0 - 2.1, 45.9, t, (.72, .80), W3(.45, -3.05, .3))
    elif t < 53.7:                                 # the take-up lever pulls the lock into the cloth
        p = keys(t, [[46, .675], [48.6, .745], [51.2, .90], [52.6, .94], [53.7, .999]]); mech(p)
        cam_at(t, [(46.0, *near(0, -2.0, 7.2, .2, .07)), (48.8, *near(-.4, -.6, 9.0, -.05, .1)), (51.5, *near(-.9, .1, 6.0, 0, .08)), (53.7, *near(-1.1, .2, 5.0, -.04, .06))], .35, 70)
        label('LOCKED INSIDE', 51.3, 53.6, t, (.62, .76), W3(-.05, .22, .15), True)
    elif t < 60.1:                                 # Howe
        closeup(False); show(M, False); spin = (t - 53.7) * 7
        cam_at(t, [(53.7, (-9.5, -12, 3.6), (-2.6, 0, 1.5)), (60.1, (3.0, -19.5, 6.2), (-.2, 0, 1.8))], .7, 58)
        label('ELIAS HOWE, 1846', 55.0, 60.0, t, (.5, .88), None, False)
    else:                                          # a row of stitches
        c = (t - 60.1) * 1.3; p = c % 1
        mech(p, count=2 + int(c)); show(BOB, False); bot_t.set(None)
        cam_at(t, [(60.1, *near(-1.6, .1, 6.4, -.28, .14)), (63.3, *near(-2.6, .1, 8.4, -.14, .12))], .5, 70)
    if t >= 10.1 and t < 15.9 or 53.7 <= t < 60.1:
        wheel.rotation_euler = (spin, 0, 0)
        nbar.location.z = 1.75 + .22 * math.sin(spin * 2); pbar.location.z = 1.35
        ext_thread.set([(.6, -.4, 5.7), (-1.5, -.6, 5.1), (-3.7, -.82, 3.95), (-3.95, -.8, 2.9 + .15 * math.sin(spin * 2)), (-3.75, -.7, 2.0), (-4.1, -.2, .95 + .2 * math.sin(spin * 2)), (-4.1, -.05, .2)], .1)
        for i, d in enumerate(dash): d.location.x = -4.3 - ((i * .22 + spin * .09) % 2.4)
    fill.hide_render = not (M.children and not needle.hide_render)

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    pct = int(os.environ.get('PCT', 100)); setres(pct, int(os.environ.get('SAMPLES', 16)))
    if sys.argv[2] == '--shard':
        i, n = int(sys.argv[3]), int(sys.argv[4]); todo = list(range(i, N, n))
    else:
        todo = [int(float(x) * FPS) for x in sys.argv[2:]]
    for f in todo:
        a = time.time(); frame(scene_time(f / FPS))
        S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 94
        S.render.filepath = os.path.join(out, 'f%05d.jpg' % f); bpy.ops.render.render(write_still=True)
        json.dump(LAB, open(os.path.join(out, 'f%05d.json' % f), 'w'))
        print('FRAME', f, round(time.time() - a, 1), flush=True)
