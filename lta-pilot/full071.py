# Full-length 071, "This Train Had No Engine". Narration: voice_full.py. Drawing: full071_a/b/c.py.
#   python3 full071.py                      render out/071-full.mp4 and the shot list work/071full/shots.json
#   python3 full071.py --peek 2 [5 9]       contact sheet: section 2, all shots at 60 % (or at the given seconds)
#   python3 full071.py --sheet 2            whole film, one frame every 2 s, in pages
import json, math, sys
from PIL import Image, ImageDraw
import kit
from kit import *
from full071_a import SHOTS, B
for m in ('full071_b', 'full071_c', 'full071_d'):
    if (kit.HERE / (m + '.py')).exists():
        __import__(m)

HEADS = [
    ('How does a train run with no engine?', 'Britain, Ireland and France, 1840 to 1860.'),
    ('What pushed the train?', 'Thin air in front, full air behind.'),
    ('How can a sealed pipe have a slot?', 'A lid that opens only where opening costs nothing.'),
    ('Did it work on a real hill?', 'From a test track in London to a hill in Ireland.'),
    ('Why leave the engine at home?', 'Brunel said yes. Stephenson said no.'),
    ('What happens when two tracks cross?', 'London and Paris, 1846 to 1860.'),
    ('What did Brunel build in Devon?', 'South Devon Railway, 1847 to 1848.'),
    ('Did rats eat the railway?', 'The popular answer, checked against the report.'),
    ('What turned the leather black?', 'Tannin, water and iron.'),
    ('Could it have been saved?', 'August and September 1848.'),
    ('Where you see it today', 'The same slot, with a better lid.'),
    ('Would you have paid for one more try?', 'One more try with air, or back to locomotives.'),
]
# The scenes are timed on the narration at its original rate (TIMING, DUR). When the narration was made faster
# (voice_full.py --rate), every frame time is mapped back to that clock between the start and end of each sentence,
# so drawings, labels and cuts stay on the same words.
WORK = kit.HERE / 'work/071full'
NOW = json.loads((WORK / 'timing.json').read_text())
TIMING = json.loads((WORK / 'timing-draw.json').read_text()) if (WORK / 'timing-draw.json').exists() else NOW
DUR = [math.ceil((x['dur'] + .35) * F) / F for x in TIMING]
LEN = [math.ceil((x['dur'] + x.get('tail', .35)) * F) / F for x in NOW]


def knots(i):
    if TIMING is NOW:
        return [(0, 0), (DUR[i], DUR[i])]
    n, o = NOW[i], TIMING[i]
    out = [(0.0, 0.0)]
    for k, (a, z) in enumerate(zip(n['starts'], n['ends'])):
        gap = (n['starts'] + [n['dur']])[k + 1] - z
        out += [(a, o['starts'][k]), (z, (o['starts'] + [o['dur']])[k + 1] - gap)]
    return out + [(LEN[i], DUR[i])]


KNOTS = [knots(i) for i in range(len(NOW))]
if TIMING is not NOW:
    import full071_a
    full071_a.FILM[0] = sum(DUR) / sum(LEN)


def warp(i, t, back=False):
    """Film time to drawing time in section i, or back."""
    q = [(b, a) for a, b in KNOTS[i]] if back else KNOTS[i]
    for (a0, b0), (a1, b1) in zip(q, q[1:]):
        if t <= a1:
            return lerp(b0, b1, (t - a0) / (a1 - a0)) if a1 > a0 else b1
    return q[-1][1]


def plan_of(i):
    sc = Scene(TIMING[i], DUR[i], 0)
    rows = sorted(SHOTS.get(i, []), key=lambda r: r[0])
    t = [0.0 if n == 0 else sc.at(r[1], r[2]) for n, r in enumerate(rows)] + [DUR[i]]
    return rows, t


PLANS = [plan_of(i) for i in range(len(TIMING))]


def draw(i, sc, im):
    sc = Scene(TIMING[i], DUR[i], warp(i, sc.t))
    rows, t = PLANS[i]
    n = max(k for k in range(len(rows)) if t[k] <= sc.t + 1e-6)
    rows[n][5](B(sc, t[n], t[n + 1]), im)


# drawing functions that hold two different pictures, and the sentence where the second one starts
SPLIT = {(9, 4): 5, (9, 9): 10, (11, 0): 1}


def shot_list():
    out, base = [], 0.0
    for i, (rows, t) in enumerate(PLANS):
        sc = Scene(TIMING[i], DUR[i], 0)
        for n, r in enumerate(rows):
            ends = [t[n + 1]] if (i, r[0]) not in SPLIT else [sc.at(SPLIT[i, r[0]]), t[n + 1]]
            a = t[n]
            for m, z in enumerate(ends):
                portrait = (i, r[0]) == (9, 9) and m == 0
                out.append({'section': i, 'sentence': r[1] if m == 0 else SPLIT[i, r[0]], 'type': 'archive' if portrait else r[3], 'key': 'brunel2' if portrait else r[4],
                            'start': round(base + warp(i, a, True), 2), 'seconds': round(warp(i, z, True) - warp(i, a, True), 2)})
                a = z
        base += LEN[i]
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    out = kit.HERE / 'out' / '071-full.mp4'
    if args and args[0] in ('--peek', '--sheet'):
        sys.argv = ['x', '--stills', '100000']
        kit.render('071full', 'THE ATMOSPHERIC RAILWAY', HEADS, draw, out)
        base = [sum(LEN[:i]) for i in range(len(LEN))]
        if args[0] == '--peek':
            i = int(args[1])
            rows, t = PLANS[i]
            times = [base[i] + float(x) for x in args[2:]] or [base[i] + warp(i, t[n] + (t[n + 1] - t[n]) * f, True) for n in range(len(rows)) for f in ((.35, .9) if t[n + 1] - t[n] > 5.5 else (.7,))]
        else:
            times = [k * float(args[1]) for k in range(int(sum(LEN) / float(args[1])))]
        w, cols, per = (640, 3, 18) if args[0] == '--peek' else (384, 6, 60)
        h = w * 9 // 16
        kit._FRAME = lambda q: kit.render.frame(min(int(q * F), round(sum(LEN) * F) - 1)).resize((w, h), Image.LANCZOS)
        with kit.Pool(4) as pool:
            ims = pool.map(kit._FRAME_CALL, times)
        for p in range(0, len(ims), per):
            part_ = ims[p:p + per]
            s = Image.new('RGB', (cols * (w + 4), ((len(part_) + cols - 1) // cols) * (h + 4)))
            for j, im in enumerate(part_):
                s.paste(im, ((j % cols) * (w + 4), (j // cols) * (h + 4)))
                ImageDraw.Draw(s).text(((j % cols) * (w + 4) + w - 44, (j // cols) * (h + 4) + h - 16), f'{times[p + j]:.1f}', fill=(190, 0, 0))
            s.save(kit.HERE / f'work/071full/{args[0][2:]}{args[1] if args[0] == "--peek" else ""}_{p // per}.jpg', quality=85)
        print(len(ims), 'frames')
    else:
        (kit.HERE / 'work/071full/shots.json').write_text(json.dumps(shot_list(), indent=1))
        kit.render('071full', 'THE ATMOSPHERIC RAILWAY', HEADS, draw, out)
