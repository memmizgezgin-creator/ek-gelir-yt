# Pilot voice: am_michael only, one pass per video. Writes work/<video>/voiceN.wav and timing.json (sentence starts).
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
SR = 24000
HERE = Path(__file__).parent
MASTER = 'highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2'
video, models = sys.argv[1], Path(sys.argv[2])
k = Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
voice = k.get_voice_style('am_michael')
out = HERE / 'work' / video
out.mkdir(parents=True, exist_ok=True)
timing = []
for i, line in enumerate((HERE / video / 'script.txt').read_text().splitlines()):
    sents = re.split(r'(?<=[.!?])\s+', line.strip())
    chunks, starts, pos = [np.zeros(int(.2 * SR), np.float32)], [], int(.2 * SR)
    for si, sent in enumerate(sents):
        n = len(sent.split())
        speed = .95 * (.94 if n <= 8 else 1.02 if n >= 18 else 1.)
        a, sr = k.create(sent, voice=voice, speed=speed, lang='en-us')
        assert sr == SR
        a = a.astype(np.float32)
        nxt = sents[si + 1] if si + 1 < len(sents) else ''
        gap = np.zeros(int((.7 if sent.endswith('?') else .55 if nxt and len(nxt.split()) <= 8 else .25) * SR), np.float32)
        starts.append(pos / SR)
        chunks += [a, gap]
        pos += len(a) + len(gap)
    a = np.concatenate(chunks)
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', MASTER,
                        '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=a.tobytes(), capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.float32)
    a = a / max(float(np.max(np.abs(a))), .01) * .89
    sf.write(out / f'voice{i}.wav', a, SR)
    timing.append({'dur': len(a) / SR, 'starts': starts, 'sentences': sents})
    print(i, round(len(a) / SR, 2), [round(s, 1) for s in starts], flush=True)
(out / 'timing.json').write_text(json.dumps(timing, indent=1))
