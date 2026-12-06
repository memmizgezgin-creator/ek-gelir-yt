"""Check voice samples: Whisper transcript vs the script (word error rate), silence, clipping, repeats.

python tools/voice_check.py out/voice-lab  -> out/voice-lab/check.json and a printed table
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
from common import speakable  # noqa: E402

import ast  # noqa: E402
_src = ast.parse((Path(__file__).resolve().parent / "voice_lab.py").read_text())
TEXT = next(ast.literal_eval(n.value) for n in _src.body if isinstance(n, ast.Assign) and n.targets[0].id == "TEXT")


def words(s: str) -> list[str]:
    return re.findall(r"[a-z']+", s.lower().replace("-", " "))


def wer(ref: list[str], hyp: list[str]) -> float:
    d = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, d[0] = d[0], i
        for j, h in enumerate(hyp, 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r != h))
            prev, d[j] = d[j], cur
    return d[-1] / max(1, len(ref))


def pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def main() -> None:
    root = Path(sys.argv[1])
    ref = words(speakable(TEXT))
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    report = {}
    for f in sorted(root.rglob("*.mp3")):
        segs, _ = model.transcribe(str(f), beam_size=5, vad_filter=True, condition_on_previous_text=False)
        text = " ".join(s.text.strip() for s in segs)
        hyp = words(text)
        a = pcm(f)
        frames = a[: len(a) // 1600 * 1600].reshape(-1, 1600)          # 100 ms frames
        rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-12)
        silent = rms < 0.003
        longest = run = 0
        for s in silent:
            run = run + 1 if s else 0
            longest = max(longest, run)
        tri = [" ".join(hyp[i:i + 3]) for i in range(len(hyp) - 2)]
        repeats = len(tri) - len(set(tri))
        r = {"wer": round(wer(ref, hyp), 3), "words": len(hyp), "seconds": round(len(a) / 16000, 1),
             "longest_silence_s": round(longest / 10, 1), "clipped_pct": round(float((np.abs(a) > 0.99).mean() * 100), 3),
             "repeated_trigrams": repeats, "transcript": text}
        r["ok"] = r["wer"] <= 0.12 and r["longest_silence_s"] <= 1.5 and r["clipped_pct"] < 0.1 and repeats <= 2
        report[str(f.relative_to(root))] = r
        print(f"{'OK  ' if r['ok'] else 'FAIL'} {f.relative_to(root)}  wer {r['wer']}  silence {r['longest_silence_s']}s  "
              f"clip {r['clipped_pct']}%  repeats {repeats}\n     {text[:300]}", flush=True)
    (root / "check.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
