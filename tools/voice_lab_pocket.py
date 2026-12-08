"""Render the voice-lab paragraph with Kyutai Pocket TTS male voices (free, CPU). Writes out/voice-lab-pocket/<voice>.mp3."""
import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from common import speakable  # noqa: E402

src = ast.parse((ROOT / "tools" / "voice_lab.py").read_text())
TEXT = next(ast.literal_eval(n.value) for n in src.body if isinstance(n, ast.Assign) and n.targets[0].id == "TEXT")
out = ROOT / "out" / "voice-lab-pocket"
out.mkdir(parents=True, exist_ok=True)
for v in sys.argv[1].split(","):
    wav = out / f"{v}.wav"
    subprocess.run(["pocket-tts", "generate", "--voice", v, "--text", speakable(TEXT), "--output-path", str(wav)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "128k", str(out / f"{v}.mp3")], check=True)
    wav.unlink()
    print("done", v)
