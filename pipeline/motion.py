"""2.5D parallax: turn one still into a short clip with real depth movement (free, CPU).

Depth Anything V2 Small estimates depth; near pixels move more than far ones while the
camera drifts, so a flat photo reads as filmed. About 1 to 2 s of CPU per clip.

    python pipeline/motion.py IMAGE OUT.mp4 --seconds 4 --move right
"""
import argparse
import subprocess
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image


@lru_cache(maxsize=1)
def depth_model():
    from transformers import pipeline
    return pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")


def depth_map(img: Image.Image) -> np.ndarray:
    d = np.asarray(depth_model()(img)["depth"], dtype=np.float32)
    d = cv2.resize(d, img.size, interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / max(1e-6, d.max() - d.min())          # 1 = near
    return cv2.GaussianBlur(d, (0, 0), sigmaX=img.size[0] / 150)


def render(src: str, dst: str, seconds: float, move: str = "right", w: int = 1280, h: int = 720,
           fps: int = 25, strength: float = 0.035) -> None:
    img = Image.open(src).convert("RGB")
    # cover the frame with 10 % overscan so edges never show
    s = max(w / img.width, h / img.height) * 1.10
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    arr = np.asarray(img)
    dep = depth_map(img)
    ih, iw = arr.shape[:2]
    ox, oy = (iw - w) / 2, (ih - h) / 2
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    dcrop = dep[int(oy):int(oy) + h, int(ox):int(ox) + w]
    n = max(2, round(seconds * fps))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "19", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / (n - 1)
        e = t * t * (3 - 2 * t)                                  # ease in/out
        k = (e - 0.5) * 2                                        # -1 .. 1
        amp = strength * w
        if move in ("right", "left"):
            sx, sy, z = (1 if move == "right" else -1) * k * amp, 0.0, 1.0 + 0.03 * e
        elif move == "up":
            sx, sy, z = 0.0, -k * amp * 0.6, 1.0 + 0.03 * e
        else:                                                    # "in": dolly in, near grows faster
            sx, sy, z = 0.0, 0.0, 1.0 + 0.06 * e
        # backward warp: near pixels shift more (parallax), whole frame zooms a little
        zx = (gx - w / 2) / z + w / 2
        zy = (gy - h / 2) / z + h / 2
        par = (dcrop - 0.5)
        mx = ox + zx - sx * par - (move == "in") * (gx - w / 2) * 0.05 * e * par
        my = oy + zy - sy * par - (move == "in") * (gy - h / 2) * 0.05 * e * par
        frame = cv2.remap(arr, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--seconds", type=float, default=4)
    ap.add_argument("--move", default="right", choices=["right", "left", "up", "in"])
    a = ap.parse_args()
    render(a.src, a.dst, a.seconds, a.move)
