# Narration for a full-length video from scripts/<id>-*.md: am_michael only, one wav per "## " section.
# usage: python3 voice_full.py 071 <modeldir> [section ...] [--rate 1.25]   -> work/<id>full/voiceN.wav + timing.json
# --rate time-stretches the same take (Kokoro's own speed setting is not linear: 1.25 gave 1.18): same pitch, and the pauses between sentences keep their length.
# The scenes are timed on the rate 1 narration, so that timing is kept as timing-draw.json (see full071.py).
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
SR = 24000
HERE = Path(__file__).parent
MASTER = 'highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2'
# spoken forms only; the script and the screen keep the real spelling
SAY = {'Dalkey': 'Dawkey', 'Isambard': 'Izzambard', 'Saint-Germain': 'San Zhermann', 'Porto Alegre': 'Porto Allegray', 'sulphur': 'sulfur'}
YEAR = {'1840': 'eighteen forty', '1843': 'eighteen forty-three', '1844': 'eighteen forty-four', '1847': 'eighteen forty-seven',
        '1848': 'eighteen forty-eight', '1854': 'eighteen fifty-four', '1860': 'eighteen sixty', '1950': 'nineteen fifty', '2013': 'twenty thirteen'}


def say(s):
    left = set(re.findall(r'\d+', s)) - set(YEAR)
    assert not left, left  # espeak reads 1848 as a quantity, so every number needs a spoken form
    for a, b in {**SAY, **YEAR}.items():
        s = s.replace(a, b)
    return s


def stretch(a, rate):
    if rate == 1:
        return a
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={rate}',
                        '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=a.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)


def sections(video):
    p = [f for f in (HERE.parent / 'scripts').glob(video + '-*.md') if not f.name.endswith('-check.md')][0]
    body = p.read_text().split('\n---\n', 1)[1]
    out = []
    for block in re.split(r'^## ', body, flags=re.M)[1:]:
        lines = [l for l in block.splitlines() if l.strip() and not l.startswith('images:')]
        out.append((lines[0], [re.split(r'(?<=[.!?])\s+(?=[A-Z"])|(?<=[.!?]")\s+(?=[A-Z])', l.strip()) for l in lines[1:]]))
    return out


if __name__ == '__main__':
    RATE = 1.0
    if '--rate' in sys.argv:
        n = sys.argv.index('--rate')
        RATE = float(sys.argv[n + 1])
        del sys.argv[n:n + 2]
    video, models, only = sys.argv[1], Path(sys.argv[2]), [int(x) for x in sys.argv[3:]]
    k = Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
    voice = k.get_voice_style('am_michael')
    out = HERE / 'work' / (video + 'full')
    out.mkdir(parents=True, exist_ok=True)
    tj = out / 'timing.json'
    old = json.loads(tj.read_text()) if tj.exists() else []
    draw = out / 'timing-draw.json'
    if RATE != 1 and not draw.exists():
        draw.write_text(tj.read_text())
    timing, talk = [], 0.0
    for i, (head, pars) in enumerate(sections(video)):
        if only and i not in only:
            timing.append(old[i])
            continue
        chunks, starts, ends, sents, pos = [np.zeros(int(.35 * SR), np.float32)], [], [], [], int(.35 * SR)
        for par in pars:
            for si, sent in enumerate(par):
                n = len(sent.split())
                a, sr = k.create(say(sent), voice=voice, speed=.97 * (.94 if n <= 6 else 1.02 if n >= 18 else 1.), lang='en-us')
                a = stretch(a.astype(np.float32), RATE)
                talk += len(a) / SR
                last = si == len(par) - 1
                gap = np.zeros(int((.7 if sent.endswith('?') else .55 if last else .28) * SR), np.float32)
                starts.append(pos / SR)
                sents.append(sent)
                chunks += [a, gap]
                ends.append((pos + len(a)) / SR)
                pos += len(a) + len(gap)
        a = np.concatenate(chunks)
        p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', MASTER,
                            '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=a.tobytes(), capture_output=True, check=True)
        a = np.frombuffer(p.stdout, np.float32)
        a = a / max(float(np.max(np.abs(a))), .01) * .89
        sf.write(out / f'voice{i}.wav', a, SR)
        timing.append({'dur': len(a) / SR, 'starts': starts, 'ends': ends, 'sentences': sents, 'head': head,
                       'tail': .35 if RATE == 1 else .8})   # a faster voice gets a longer breath between chapters
        print(i, head, round(len(a) / SR, 1), len(sents), flush=True)
    tj.write_text(json.dumps(timing, indent=1))
    print('total', round(sum(x['dur'] for x in timing) / 60, 2), 'min')
    print('speech', round(talk, 1), 's')
