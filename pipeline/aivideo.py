"""AI video for the illustration shots of one episode, made on a RunPod GPU (LTX-Video 13B distilled).

    python pipeline/aivideo.py <id> <shots.json>

Needs the stills from `shots.py <id> frames <shots.json>` (out/<id>/shots/f<NNN>-0.jpg) and RUNPOD_API_KEY.
Writes out/<id>/ai/f<NNN>.mp4; shots.py render picks them up automatically. Real archive photos are never sent
to the model (it warps them): they keep the depth-parallax motion from pipeline/motion.py.
Cost guard and pod deletion: tools/motion/runpod_run.py (20 USD/month cap, ledger in docs/runpod-spend.json).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOTION = (" Natural realistic motion, steady slow cinematic camera move, sparks, smoke and dust move, "
          "people breathe and work, no morphing.")


def main(vid: str, shots: str) -> None:
    spec = json.loads(Path(shots).read_text())
    out = ROOT / "out" / vid
    ai = out / "ai"
    ai.mkdir(parents=True, exist_ok=True)
    job = out / "ai-job"
    shutil.rmtree(job, ignore_errors=True)
    job.mkdir(parents=True)
    items = []
    for i, s in enumerate(spec["shots"]):
        if s["type"] != "illus" or (ai / f"f{i + 1:03d}.mp4").exists():
            continue
        f = out / "shots" / f"f{i + 1:03d}-0.jpg"
        if not f.exists():
            print(f"skip shot {i + 1}: no frame {f}")
            continue
        name = f"f{i + 1:03d}"
        shutil.copy(f, job / f"{name}.jpg")
        items.append({"name": name, "image": f"{name}.jpg", "prompt": s["prompt"] + MOTION, "seed": 2000 + i})
    if not items:
        print("nothing to do")
        return
    (job / "job.json").write_text(json.dumps({"items": items, "frames": 97}, indent=1))
    print(f"{len(items)} illustration clips -> RunPod")
    subprocess.run([sys.executable, str(ROOT / "tools" / "motion" / "runpod_run.py"), str(job), "main"], check=True,
                   cwd=ROOT)
    for f in (job / "out").glob("f*.mp4"):
        shutil.copy(f, ai / f.name)
    print(f"{len(list(ai.glob('f*.mp4')))} AI clips in {ai}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
