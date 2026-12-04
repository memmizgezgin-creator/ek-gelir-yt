"""Create DeepInfra voices from OUR synthetic male Parler samples (no real person), then read the test text with Chatterbox."""
import base64, os, subprocess, sys
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
from common import speakable

TEXT = ("In January of 1929, Time magazine reported a price that sounded like a misprint. "
        "A new material for cutting tools was selling for five hundred dollars a pound. Almost the price of platinum. "
        "And yet, the machinists who tried it did not complain. "
        "Because this grey, unremarkable little tip could cut steel four times faster than anything they had ever held. "
        "It came from a lamp factory in Germany, and it was born from a problem with light bulbs.")
H = {"Authorization": f"bearer {os.environ['DEEPINFRA_API_KEY']}"}
SRC = {"engineer": "out/voice-lab/parler-tts-mini-v1.1-picked/1-old-engineer.mp3",
       "gravel": "out/voice-lab/parler-tts-mini-v1.1-picked/5-storyteller-gravel.mp3"}
out = Path("out/voice-lab-di2"); out.mkdir(parents=True, exist_ok=True)
for name, src in SRC.items():
    r = None
    for url in ["https://api.deepinfra.com/v1/voices/add", "https://api.deepinfra.com/v1/voices", "https://api.deepinfra.com/v1/voice/add"]:
        with open(src, "rb") as f:
            r = requests.post(url, headers=H, data={"name": f"lta-{name}", "description": "synthetic male narrator, own generated sample"},
                              files={"audio": (Path(src).name, f, "audio/mpeg")}, timeout=300)
        print("try", url, r.status_code, r.text[:300], flush=True)
        if r.ok:
            break
    if not r.ok:
        continue
    vid = r.json().get("voice_id") or r.json().get("id")
    for model in ["ResembleAI/chatterbox", "ResembleAI/chatterbox-turbo"]:
        for exa in ([0.5] if "turbo" in model else [0.3, 0.6]):
            body = {"text": speakable(TEXT), "voice_id": vid, "response_format": "mp3", "exaggeration": exa, "cfg": 0.4}
            q = requests.post(f"https://api.deepinfra.com/v1/inference/{model}", headers=H, json=body, timeout=300)
            tag = f"{name}-{model.split('/')[-1]}-{exa}"
            print(tag, q.status_code, q.text[:200] if not q.ok else "", flush=True)
            if not q.ok:
                continue
            a = q.json().get("audio", "")
            a = a.split(",", 1)[1] if a.startswith("data:") else a
            raw = out / f"{tag}.raw"; raw.write_bytes(base64.b64decode(a))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5",
                            "-ar", "44100", "-b:a", "160k", str(out / f"{tag}.mp3")])
            raw.unlink()
