"""Which moments of an uploaded video YouTube offers as its three thumbnails: python frames.py VIDEO_ID FILE.mp4 [pictures folder]"""
import subprocess, sys, os
import numpy as np, requests
from PIL import Image
import io
vid, f, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); W, H = 48, 27
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"fps=5,scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32); print("duration", dur, "frames", len(A))
for n in ("hqdefault", "hq1", "hq2", "hq3"):
    r = requests.get(f"https://i.ytimg.com/vi/{vid}/{n}.jpg", timeout=20); print(n, r.status_code, len(r.content), end=" ")
    if r.status_code != 200:
        print(); continue
    im = Image.open(io.BytesIO(r.content)).convert("RGB"); im.save(f"{out}/{vid}_{n}.jpg"); w, h = im.size
    if w / h < 1.5:                                           # 4:3 picture with black bars
        k = round(h - w * 9 / 16) // 2; im = im.crop((0, k, w, h - k))
    e = np.abs(A - np.asarray(im.resize((W, H), Image.BOX), np.float32)).mean((1, 2, 3)); b = int(e.argmin()); near = np.where(e < e.min() + 1.0)[0]
    print(f"best {b / 5:.1f} s = {b / 5 / dur:.3f} of the video, difference {e.min():.1f}, equally good {near[0] / 5:.1f}-{near[-1] / 5:.1f}")
