# QA: 2 s contact sheets plus the longest stretch without visible change (header, footer and progress bar excluded).
import subprocess, sys, numpy as np
from PIL import Image
v = sys.argv[1]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'fps=2,crop=1920:760:0:235,scale=384:152,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, 152, 384).astype(int)
moved = (np.abs(a[1:] - a[:-1]) > 14).mean(axis=(1, 2)) * 100
still = best = end = 0
for i, m in enumerate(moved):
    still = 0 if m > .25 else still + .5
    if still > best: best, end = still, (i + 1) / 2
print(v, 'longest nearly still stretch', best, 's, ending at', end)
