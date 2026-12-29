# Files the uploader needs for 071 (out/071): credits, chapters, captions. Run after full071.py.
import json, re, textwrap
from pathlib import Path
L = Path(__file__).resolve().parent; O = L.parent / 'out/071'; W = L / 'work/071full'
T = json.loads((W / 'timing.json').read_text()); S = json.loads((W / 'shots.json').read_text())
P = json.loads((L / 'archive/picks071full.json').read_text())
heads = re.findall(r'^## (.+)$', (L.parent / 'scripts/071-atmospheric-railway.md').read_text(), re.M)
start = [min(r['start'] for r in S if r['section'] == i) for i in range(len(T))]
end = start[1:] + [S[-1]['start'] + S[-1]['seconds']]
json.dump({'sections': [{'index': i + 1, 'title': h, 'images': [], 'start': round(a, 3), 'end': round(b, 3)}
          for i, (h, a, b) in enumerate(zip(heads, start, end))]}, open(O / 'timeline.json', 'w'), indent=2)
C = []
for c in json.loads((W / 'credits.json').read_text()):
    a = [x.strip() for x in c['credit'].split('|')]
    who = re.sub(r'^Photo: ', '', a[0]); where = a[-1]
    artist = who if 'Wikimedia' in where or 'No known' in where else f'{who}, via {where}'
    C.append({**c, 'title': P[c['key']]['caption'], 'artist': artist, 'credit': ''})
json.dump(C, open(O / 'credits.json', 'w'), indent=1, ensure_ascii=False)
(O / 'credits.txt').write_text('Image credits for video 071\n\n' + ''.join(
    f"{c['file']}: {c['title']} | {c['artist']} | {c['license']} | {c['source']}\n" for c in C))
def ts(t):
    ms = round(t * 1000); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
n, out = 0, []
for i, x in enumerate(T):
    for a, b, s in zip(x['starts'], x['ends'], x['sentences']):
        parts = textwrap.wrap(s, max(40, -(-len(s) // -(-len(s) // 80)) + 6)); tot = sum(map(len, parts)); t = a
        for p in parts:
            u = t + (b - a) * len(p) / tot; n += 1
            out.append(f'{n}\n{ts(start[i] + t)} --> {ts(start[i] + u)}\n' + '\n'.join(textwrap.wrap(p, 43)) + '\n'); t = u
(O / '071.srt').write_text('\n'.join(out))
print(len(C), 'credits', n, 'captions', [f'{int(a)//60}:{int(a)%60:02d}' for a in start])
