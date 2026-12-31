"""Put the whole film's frames together: first-minute render, later 3D render, archive stills.

    python lta3d/assemble.py FIRST_DIR REST_DIR ASSETS OUT     # FIRST/REST already through overlay.py
"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
first, rest, assets, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
plan = json.load(open(os.path.join(HERE, 'plan-full.json')))
total = int(round(plan[-1]['end'] * 24))
name = 'f%05d.jpg'
for d in (first, rest):
    for f in os.listdir(os.path.join(d, 'o')):
        shutil.copy(os.path.join(d, 'o', f), os.path.join(out, f))
last = max(int(f[1:6]) for f in os.listdir(os.path.join(first, 'o')))
for n in range(last + 1, int(round(plan[0]['end'] * 24))):        # hold the last frame of the first minute
    shutil.copy(os.path.join(out, name % last), os.path.join(out, name % n))
subprocess.run([sys.executable, os.path.join(HERE, 'archive.py'), os.path.join(HERE, 'plan-full.json'), assets, out], check=True)
howe = [dict(p, pool='a') for p in json.load(open(os.path.join(HERE, 'plan-60.json')))]
json.dump(howe, open('/tmp/plan-howe-patent.json', 'w'))
subprocess.run([sys.executable, os.path.join(HERE, 'archive.py'), '/tmp/plan-howe-patent.json', assets, out], check=True)
missing = [n for n in range(total) if not os.path.exists(os.path.join(out, name % n))]
if missing: sys.exit(f'{len(missing)} frames missing, first {missing[:5]}')
print(total, 'frames')
