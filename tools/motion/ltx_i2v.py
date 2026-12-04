"""Feasibility test: open-source image-to-video (LTX-Video 2B) on a CPU-only runner.

Logs seconds per clip so we know whether free Actions minutes can make a few hero shots
per episode. No paid API.

    python tools/motion/ltx_i2v.py IMAGE OUT.mp4 "prompt"
"""
import sys
import time

import torch
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video, load_image

torch.set_num_threads(max(1, torch.get_num_threads()))
src, dst, prompt = sys.argv[1], sys.argv[2], sys.argv[3]
steps = int(sys.argv[4]) if len(sys.argv) > 4 else 20
t0 = time.time()
pipe = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=torch.bfloat16)
print(f"load {time.time() - t0:.0f}s", flush=True)
img = load_image(src).resize((512, 288))
t1 = time.time()
video = pipe(image=img, prompt=prompt,
             negative_prompt="worst quality, inconsistent motion, blurry, jittery, distorted, text, watermark",
             width=512, height=288, num_frames=49, num_inference_steps=steps,
             generator=torch.Generator().manual_seed(7)).frames[0]
print(f"generate {time.time() - t1:.0f}s for 49 frames, {steps} steps", flush=True)
export_to_video(video, dst, fps=24)
