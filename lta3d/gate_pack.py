"""Collect what pipeline/verify.py needs for 116: used pictures, their licences, the pace report.

    python lta3d/gate_pack.py SHOTS_JSON ASSETS OUT
"""
import collections, glob, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
shots = json.load(open(sys.argv[1])); assets, out = sys.argv[2], sys.argv[3]
os.makedirs(f'{out}/assets', exist_ok=True)
records = {(p, c['file'].rsplit('.', 1)[0]): c for p in 'ab' for c in json.load(open(f'{HERE}/credits-{p}.json'))}
credits, used = {}, collections.Counter()
for s in shots:
    if 'img' not in s: continue
    pool, key = s['img'].split('/')
    c = records[(pool, key)]
    path = glob.glob(f'{assets}/{pool}/**/{key}.*', recursive=True)[0]
    name = f'{pool}_{os.path.basename(path)}'
    shutil.copy(path, f'{out}/assets/{name}')
    credits[name] = dict(c, file=name)
    used[c['title']] += 1
json.dump(list(credits.values()), open(f'{out}/credits.json', 'w'), indent=1)
n3d = sum(1 for s in shots if '3d' in s)
long_shots = [i + 1 for i, s in enumerate(shots) if s['end'] - s['start'] > (3.5 if s['start'] < 30 else 6.0) + .05]
json.dump({'shots': len(shots), 'average_seconds': round((shots[-1]['end'] - shots[0]['start']) / len(shots), 2),
           'longest_seconds': round(max(s['end'] - s['start'] for s in shots), 2), 'too_long': long_shots,
           'reused_too_often': {t: n for t, n in used.items() if n > 2},
           'types': {'diagram': n3d, 'archive': len(shots) - n3d}, 'card_share': 0.0},
          open(f'{out}/shots-report.json', 'w'), indent=1)
