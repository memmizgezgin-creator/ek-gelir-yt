# Pilot voice: am_michael only, one pass for the whole sample, same mastering as pipeline/tts.py.
import re, subprocess
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from pathlib import Path
SR = 24000
k = Kokoro('kokoro-v1.0.onnx', 'voices-v1.0.bin')
voice = k.get_voice_style('am_michael')
MASTER = 'highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2'
for i, line in enumerate(Path('script.txt').read_text().splitlines()):
    sents = re.split(r'(?<=[.!?])\s+', line)
    chunks = [np.zeros(int(.2 * SR), np.float32)]
    for si, sent in enumerate(sents):
        n = len(sent.split())
        speed = .95 * (.94 if n <= 8 else 1.02 if n >= 18 else 1.)
        a, sr = k.create(sent, voice=voice, speed=speed, lang='en-us'); assert sr == SR
        chunks.append(a.astype(np.float32))
        nxt = sents[si + 1] if si + 1 < len(sents) else ''
        gap = .7 if sent.endswith('?') else .55 if nxt and len(nxt.split()) <= 8 else .25
        chunks.append(np.zeros(int(gap * SR), np.float32))
    a = np.concatenate(chunks)
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', MASTER, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=a.tobytes(), capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.float32); a = a / max(float(np.max(np.abs(a))), .01) * .89
    sf.write(f'voice{i}.aiff', a, SR, format='AIFF'); print(i, len(a) / SR, flush=True)
