"""Runs ON the RunPod GPU pod. Small HTTP service for image-to-video jobs.

GET  /health        -> {"ready": bool, "model": str, "error": str}
POST /job           -> JSON {"items": [{"name", "image_b64", "prompt"}], "frames": 97, "fps": 24}
GET  /status        -> {"done": n, "total": n, "running": bool, "log": [...]}
GET  /out/<name>    -> generated mp4

No credentials live on the pod. A dead-man switch in the start command removes the pod
after a fixed time even if the GitHub job dies.
"""
import base64
import io
import json
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import torch
from PIL import Image

OUT = Path("/workspace/out")
OUT.mkdir(parents=True, exist_ok=True)
STATE = {"ready": False, "model": "", "error": "", "done": 0, "total": 0, "running": False, "log": []}
PIPE = {}
NEG = "worst quality, inconsistent motion, blurry, jittery, distorted, morphing, text, watermark, cartoon"


def log(msg):
    STATE["log"].append(f"{time.strftime('%H:%M:%S')} {msg}")
    print(msg, flush=True)


def load():
    try:
        _load()
    except Exception:
        STATE["error"] = traceback.format_exc()[-1500:]
        log("model load failed")


def _load():
    t = time.time()
    import importlib
    for mod in ("torch", "transformers", "diffusers", "sentencepiece"):   # show the real import error, not diffusers' wrapper
        try:
            m = importlib.import_module(mod)
            log(f"{mod} {getattr(m, '__version__', '')}")
        except Exception as e:
            raise RuntimeError(f"import {mod} failed: {e!r}")
    try:
        from diffusers import LTXConditionPipeline
        pipe = LTXConditionPipeline.from_pretrained("Lightricks/LTX-Video-0.9.7-distilled", torch_dtype=torch.bfloat16)
        PIPE.update(pipe=pipe.to("cuda"), kind="0.9.7-distilled-13B")
    except Exception as e:                                       # fall back to the 2B model
        log(f"13B distilled failed: {e!r}; trying 2B")
        from diffusers import LTXImageToVideoPipeline
        pipe = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video-0.9.5", torch_dtype=torch.bfloat16)
        PIPE.update(pipe=pipe.to("cuda"), kind="0.9.5-2B")
    STATE.update(ready=True, model=PIPE["kind"])
    log(f"model {PIPE['kind']} ready in {time.time() - t:.0f}s")


def fit(img, w=832, h=480):
    img = img.convert("RGB")
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def run(job):
    from diffusers.utils import export_to_video
    STATE.update(running=True, done=0, total=len(job["items"]))
    frames, fps = int(job.get("frames", 97)), int(job.get("fps", 24))
    try:
        for it in job["items"]:
            t = time.time()
            img = fit(Image.open(io.BytesIO(base64.b64decode(it["image_b64"]))))
            pipe, g = PIPE["pipe"], torch.Generator("cuda").manual_seed(int(it.get("seed", 7)))
            if PIPE["kind"].startswith("0.9.7"):
                from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
                video = pipe(conditions=[LTXVideoCondition(image=img, frame_index=0)], prompt=it["prompt"],
                             negative_prompt=NEG, width=832, height=480, num_frames=frames,
                             num_inference_steps=8, guidance_scale=1.0, decode_timestep=0.05,
                             image_cond_noise_scale=0.025, generator=g, output_type="pil").frames[0]
            else:
                video = pipe(image=img, prompt=it["prompt"], negative_prompt=NEG, width=832, height=480,
                             num_frames=frames, num_inference_steps=30, generator=g).frames[0]
            export_to_video(video, str(OUT / f"{it['name']}.mp4"), fps=fps)
            STATE["done"] += 1
            log(f"{it['name']}: {time.time() - t:.0f}s")
    except Exception:
        STATE["error"] = traceback.format_exc()[-1500:]
        log("job failed")
    STATE["running"] = False


class H(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path in ("/health", "/status"):
            return self._json(STATE)
        if self.path.startswith("/out/"):
            f = OUT / Path(self.path[5:]).name
            if f.exists():
                b = f.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                return self.wfile.write(b)
        self._json({"error": "not found"}, 404)

    def do_POST(self):
        if self.path != "/job" or not STATE["ready"] or STATE["running"]:
            return self._json({"error": "not ready or busy"}, 409)
        job = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        threading.Thread(target=run, args=(job,), daemon=True).start()
        self._json({"accepted": len(job["items"])})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    threading.Thread(target=load, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
