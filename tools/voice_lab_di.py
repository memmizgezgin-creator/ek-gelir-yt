"""Voice lab 2: DeepInfra-hosted TTS models read the same opening (default voices only, no cloning).
Saves out/voice-lab-di/<name>.mp3. Cost: well under 1 US cent per model.
"""
import base64
import os
import subprocess
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
from common import speakable  # noqa: E402

TEXT = ("In January of 1929, Time magazine reported a price that sounded like a misprint. "
        "A new material for cutting tools was selling for five hundred dollars a pound. Almost the price of platinum. "
        "And yet, the machinists who tried it did not complain. "
        "Because this grey, unremarkable little tip could cut steel four times faster than anything they had ever held. "
        "It came from a lamp factory in Germany, and it was born from a problem with light bulbs.")
KEY = os.environ["DEEPINFRA_API_KEY"]
MODELS = {
    "chatterbox-turbo": ("ResembleAI/chatterbox-turbo", {}),
    "chatterbox": ("ResembleAI/chatterbox", {"exaggeration": 0.6, "cfg_weight": 0.4}),
    "orpheus-leo": ("canopylabs/orpheus-3b-0.1-ft", {"voice": "leo"}),
    "orpheus-dan": ("canopylabs/orpheus-3b-0.1-ft", {"voice": "dan"}),
    "kokoro-bm-george": ("hexgrad/Kokoro-82M", {"preset_voice": ["bm_george"]}),
}
out = Path("out/voice-lab-di")
out.mkdir(parents=True, exist_ok=True)
ONLY = sys.argv[1].split(",") if len(sys.argv) > 1 else list(MODELS)
for name, (model, extra) in MODELS.items():
    if name not in ONLY:
        continue
    r = requests.post(f"https://api.deepinfra.com/v1/inference/{model}",
                      headers={"Authorization": f"bearer {KEY}"},
                      json={"text": speakable(TEXT), "input": speakable(TEXT), "output_format": "mp3", **extra}, timeout=300)
    print(name, r.status_code, r.text[:200] if r.status_code != 200 else "", flush=True)
    if r.status_code != 200:
        continue
    if "json" in r.headers.get("content-type", ""):
        j = r.json()
        a = j.get("audio") or ""
        if a.startswith("data:"):
            a = a.split(",", 1)[1]
        data = base64.b64decode(a) if a else b""
        print(name, "json keys", list(j)[:8], flush=True)
    else:
        data = r.content
    raw = out / f"{name}.raw"
    raw.write_bytes(data)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "160k", str(out / f"{name}.mp3")], check=False)
    raw.unlink()
