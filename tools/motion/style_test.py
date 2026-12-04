"""Photoreal sepia style test: 10 Stellite scenes as FLUX stills (same 5 prompts as the illustration test + 5 new),
then a RunPod image-to-video job. Compare against the illustration clips already in samples/motion-test/results.

    DEEPINFRA_API_KEY=... python tools/motion/style_test.py lab/style
"""
import base64
import io
import json
import os
import sys
from pathlib import Path

import requests
from PIL import Image

STYLE = ("Photorealistic documentary photograph from the early 1900s, monochrome sepia tone, natural window light, "
         "fine film grain, shallow depth of field, 35mm lens, historically accurate, sharp focus on the subject, no text")
MOTION = (" Natural realistic motion, steady slow cinematic camera move, sparks, smoke and dust move, "
          "people breathe and work, no morphing.")
SCENES = [  # (name, prompt, matching old illustration clip or None)
    ("p01", "A busy 1905 machine shop, rows of belt-driven lathes under overhead line shafts and leather belts, machinists in flat caps and aprons, dusty sunbeams through tall factory windows", "s01-illus"),
    ("p02", "Extreme close-up of a lathe cutting tool pressed against a spinning steel bar, the tip of the tool glowing dull red from heat, a curling chip and tiny sparks, dark background", "s04-illus"),
    ("p03", "A tired machinist in a flat cap and leather apron sharpening a worn tool bit on a large grinding wheel, sparks flying, 1905 workshop, frustrated expression", "s05-illus"),
    ("p04", "A small Indiana town street around 1905 at dusk, brick storefronts, a lit workshop window glowing warm where an inventor works late", "s06-illus"),
    ("p05", "A polished silvery metal bar on a wooden workbench in a quiet workshop, an open window behind it showing a clear night sky full of stars", "s09-illus"),
    ("p06", "Rows of lathes turning artillery shells in a First World War munitions factory, workers at every machine, overhead belts, steam and smoke in the air", None),
    ("p07", "An inventor in a leather apron pouring glowing molten metal from a crucible into a mould in a small 1900s foundry, sparks in the air", None),
    ("p08", "Close-up of a machinist's hands holding a tool bit glowing red hot beside a spinning lathe chuck, steel chips curling away", None),
    ("p09", "A large factory floor around 1912 with overhead line shafts and leather belts running to dozens of machines, steam, workers walking between them", None),
    ("p10", "A machinist in an apron examining a cutting tool under a hanging lamp at his workbench in a 1910s workshop, concentrated expression", None),
]

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
key = os.environ["DEEPINFRA_API_KEY"]
items = []
for i, (name, prompt, old) in enumerate(SCENES):
    r = requests.post("https://api.deepinfra.com/v1/inference/black-forest-labs/FLUX-1-dev",
                      headers={"Authorization": f"Bearer {key}"},
                      json={"prompt": f"{prompt}. {STYLE}", "width": 1344, "height": 768,
                            "num_inference_steps": 28, "seed": 3000 + i}, timeout=180)
    r.raise_for_status()
    img = Image.open(io.BytesIO(base64.b64decode(r.json()["images"][0].split(",", 1)[-1]))).convert("RGB")
    img.save(out / f"{name}.jpg", quality=93)
    items.append({"name": name, "image": f"{name}.jpg", "prompt": prompt + MOTION, "seed": 7})
    print(f"{name} ok", flush=True)
(out / "job.json").write_text(json.dumps({"items": items, "frames": 97}, indent=1))
(out / "pairs.json").write_text(json.dumps({n: o for n, _, o in SCENES}))
