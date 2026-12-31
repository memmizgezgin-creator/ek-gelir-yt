"""Drop real sewing machine recordings between sections of the narration (voice stays dry and unchanged).

    python lta3d/bites.py     # out/116/{narration.wav,timeline.json,116.srt}; keeps narration-dry.wav. Run once.
"""
import json, os, re, subprocess
import numpy as np, soundfile as sf

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(D, 'out', '116')
LEN, GAP = 3.2, .5                                # sound, and quiet either side of it in total
# section that the break leads into -> (recording, offset)
BREAKS = {3: ('05', .3), 4: ('03', .5), 5: ('06', 18.0), 6: ('04', 4.0), 8: ('05', 3.0), 9: ('03', 5.0)}

tl = json.load(open(os.path.join(OUT, 'timeline.json')))
assert 'bites' not in tl, 'already applied'
wav, sr = sf.read(os.path.join(OUT, 'narration.wav'), dtype='float32')
sf.write(os.path.join(OUT, 'narration-dry.wav'), wav, sr)

def clip(name, off):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(LEN), '-i', os.path.join(D, 'sounds', name + '.mp3'),
                          '-af', f'loudnorm=I=-21:TP=-3,afade=t=in:d=0.15,afade=t=out:st={LEN - .5}:d=0.5', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

cuts = []                                          # (time in the dry narration, audio to insert, section)
for sec, (name, off) in BREAKS.items():
    first = next(i for i, s in enumerate(tl['sentences']) if s['section'] == sec)
    at = (tl['sentences'][first - 1]['end'] + tl['sentences'][first]['start']) / 2
    q = np.zeros(int(sr * GAP / 2), np.float32)
    cuts.append((at, np.concatenate([q, clip(name, off), q]), sec, name))
cuts.sort(key=lambda c: c[0])
parts, prev, bites, shift = [], 0, [], 0.0
for at, snd, sec, name in cuts:
    i = int(at * sr); parts += [wav[prev:i], snd]; prev = i
    bites.append(dict(at=at, start=round(at + shift, 3), end=round(at + shift + len(snd) / sr, 3), section=sec, sound=name))
    shift += len(snd) / sr
parts.append(wav[prev:]); sf.write(os.path.join(OUT, 'narration.wav'), np.concatenate(parts), sr)

def moved(t): return round(t + sum(b['end'] - b['start'] for b in bites if b['at'] <= t), 3)
for s in tl['sentences']: s['start'], s['end'] = moved(s['start']), moved(s['end'])
for s in tl['sections']: s['start'], s['end'] = moved(s['start']), moved(s['end'])
tl['duration'] = round(tl['duration'] + shift, 3); tl['bites'] = bites
json.dump(tl, open(os.path.join(OUT, 'timeline.json'), 'w'), indent=1)

def stamp(m):
    t = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
    ms = int(round(moved(t) * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
p = os.path.join(OUT, '116.srt'); s = open(p, encoding='utf-8').read()
open(p, 'w', encoding='utf-8').write(re.sub(r'(\d\d):(\d\d):(\d\d),(\d{3})', stamp, s))
print('added', round(shift, 1), 's:', [(b['section'], b['start']) for b in bites])
