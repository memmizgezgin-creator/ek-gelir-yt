"""Put the whole film together: 3D renders cut into short shots, then archive stills.

    python lta3d/assemble.py FIRST_DIR REST_DIR ASSETS OUT     # FIRST/REST are the raw renders (jpg + label json)

A long 3D take is cut every few seconds by alternating the wide frame with a punch-in on what is being labelled.
Writes OUT/f%05d.jpg and OUT/shots.json (every visual change, for the pace check).
"""
import json, math, os, shutil, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, W, H, ZOOM = 24, 1920, 1080, 1.4
# cuts that the first-minute render already has, on its own scene clock (film.py)
FIRST_CUTS = [0, 6.7, 10.1, 15.9, 19.4, 26.0, 30.2, 37.45, 46.0, 53.7, 60.1]


def limit(t):
    return 3.2 if t < 30 else 4.6


def split(a, b):
    n = max(1, math.ceil((b - a) / limit(a) - 1e-9))
    return [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n, k % 2) for k in range(n)]


def main(first, rest, assets, out):
    plan = json.load(open(os.path.join(HERE, 'plan-full.json')))
    warp = json.load(open(os.path.join(HERE, 'warp.json')))
    patent = [dict(p, pool='a') for p in json.load(open(os.path.join(HERE, 'plan-60.json')))]
    total = int(round(plan[-1]['end'] * FPS))

    def film_time(x):                                     # scene clock -> film clock
        for (a, p), (b, q) in zip(warp, warp[1:]):
            if x <= q: return a + (b - a) * (x - p) / max(q - p, 1e-6)
        return warp[-1][0]

    takes = []                                            # continuous 3D pictures on the film clock
    open_end = plan[0]['end']
    marks = [film_time(x) for x in FIRST_CUTS] + [open_end]
    for a, b in zip(marks, marks[1:]):
        for p in patent:                                  # the patent stills cover part of the first minute
            if a < p['start'] < b: b = p['start']
            if p['start'] <= a < p['end']: a = p['end']
        if b - a > .5: takes.append((a, b))
    takes += [(p['start'], p['end']) for p in plan if 'scene' in p and p['scene'] != 'opening']

    stage = out + '-stage'
    os.makedirs(stage, exist_ok=True); os.makedirs(out, exist_ok=True)
    last_first = max(int(f[1:6]) for f in os.listdir(first) if f.endswith('.jpg'))

    def source(n):
        if n < int(round(open_end * FPS)):
            m = min(n, last_first)                        # hold the last frame of the first minute
            return os.path.join(first, f'f{m:05d}')
        return os.path.join(rest, f'f{n:05d}')

    shots = [{'start': p['start'], 'end': p['end'], 'img': p.get('pool', '') + '/' + p['img']} for p in plan if 'img' in p]
    shots += [{'start': p['start'], 'end': p['end'], 'img': 'a/' + p['img']} for p in patent]
    for t0, t1 in takes:
        for a, b, punched in split(t0, t1):
            f0, f1 = int(round(a * FPS)), int(round(b * FPS))
            shots.append({'start': round(a, 3), 'end': round(b, 3), '3d': True, 'punched': bool(punched)})
            centre = (.5, .52)
            if punched:
                lab = json.load(open(source((f0 + f1) // 2) + '.json'))
                pts = [l['anchor'] for l in lab if l['anchor']]
                if pts: centre = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
            cw, ch = W / ZOOM, H / ZOOM
            x = min(max(centre[0] * W - cw / 2, 0), W - cw); y = min(max(centre[1] * H - ch / 2, 0), H - ch)
            for n in range(f0, min(f1, total)):
                src = source(n); dst = os.path.join(stage, f'f{n:05d}')
                lab = json.load(open(src + '.json'))
                if punched:
                    Image.open(src + '.jpg').resize((W, H), Image.LANCZOS, box=(x, y, x + cw, y + ch)).save(dst + '.jpg', quality=94)
                    for l in lab:
                        if l['anchor']:
                            v = [(l['anchor'][0] * W - x) / cw, (l['anchor'][1] * H - y) / ch]
                            l['anchor'] = v if 0 < v[0] < 1 and 0 < v[1] < 1 else None
                else:
                    shutil.copy(src + '.jpg', dst + '.jpg')
                json.dump(lab, open(dst + '.json', 'w'))

    subprocess.run([sys.executable, os.path.join(HERE, 'overlay.py'), stage], check=True)
    for f in os.listdir(os.path.join(stage, 'o')):
        shutil.move(os.path.join(stage, 'o', f), os.path.join(out, f))
    subprocess.run([sys.executable, os.path.join(HERE, 'archive.py'), os.path.join(HERE, 'plan-full.json'), assets, out], check=True)
    json.dump(patent, open('/tmp/plan-patent.json', 'w'))
    subprocess.run([sys.executable, os.path.join(HERE, 'archive.py'), '/tmp/plan-patent.json', assets, out], check=True)
    missing = [n for n in range(total) if not os.path.exists(os.path.join(out, f'f{n:05d}.jpg'))]
    if missing: sys.exit(f'{len(missing)} frames missing, first {missing[:5]}')
    shots.sort(key=lambda s: s['start'])
    json.dump(shots, open(os.path.join(out, 'shots.json'), 'w'), indent=1)
    lengths = [s['end'] - s['start'] for s in shots]
    print(total, 'frames;', len(shots), 'visual changes; average', round(sum(lengths) / len(shots), 2), 'longest', round(max(lengths), 2))


if __name__ == '__main__':
    main(*sys.argv[1:5])
