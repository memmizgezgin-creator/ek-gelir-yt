"""Build a 10-scene image-to-video job from the 901 sample frames (out/901/shots/f*-0.jpg).

    python tools/motion/make_job.py samples/001-s1.shots.json lab/job
"""
import json
import shutil
import sys
from pathlib import Path

PHOTO = ("Archival photograph from the early 1900s brought to life: the people and machines in it move naturally "
         "and subtly, leather belts turn, dust in the light, slow cinematic camera push-in, vintage film look")
MOTION = (" Natural realistic motion, steady slow cinematic camera move, sparks, smoke and dust move, "
          "people breathe and work, no morphing.")

spec = json.loads(Path(sys.argv[1]).read_text())
dst = Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
items = []
for i, s in enumerate(spec["shots"]):
    if s["type"] not in ("illus", "photo"):
        continue
    f = Path(f"out/901/shots/f{i + 1:03d}-0.jpg")
    if not f.exists():
        continue
    name = f"s{i + 1:02d}-{s['type']}"
    shutil.copy(f, dst / f"{name}.jpg")
    prompt = (s["prompt"] + MOTION) if s["type"] == "illus" else PHOTO
    items.append({"name": name, "image": f"{name}.jpg", "prompt": prompt})
    if len(items) == 10:
        break
(dst / "job.json").write_text(json.dumps({"items": items, "frames": 97}, indent=1))
print(f"{len(items)} scenes -> {dst}")
