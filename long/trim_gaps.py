"""Shorten long silent gaps in an already-built episode (video + audio cut together, so pictures stay in sync).
Usage: python long/trim_gaps.py in.mp4 out.mp4"""
import subprocess, sys, json
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
SR, WIN = 16000, 0.05           # 50 ms loudness frames
MIN_GAP, MAX_GAP = 0.9, 5.0     # only touch pauses in this range (longer ones = intro/cards, left alone)
KEEP_A, KEEP_B = 0.2, 0.25      # keep 0.2 s after the line + 0.25 s before the next = 0.45 s pause

pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
n = int(SR * WIN); f = len(a) // n
db = 20 * np.log10(np.sqrt((a[:f * n].reshape(f, n) ** 2).mean(1)) + 1e-9)
dur = len(a) / SR
# background (nasheed) level = low part of the loudness histogram; voice is well above it
bed = np.percentile(db[db > -80], 15)
voice = np.percentile(db, 90)
thr = bed + max(6.0, (voice - bed) * 0.35)
quiet = db < thr
print(f"duration {dur:.1f}s bed {bed:.1f}dB voice {voice:.1f}dB threshold {thr:.1f}dB")

cuts, i = [], 0
while i < f:
    if quiet[i]:
        j = i
        while j < f and quiet[j]: j += 1
        s, e = i * WIN, j * WIN
        if MIN_GAP <= e - s <= MAX_GAP and s > 3 and e < dur - 8:
            cuts.append((s + KEEP_A, e - KEEP_B))
        i = j
    else:
        i += 1
removed = sum(e - s for s, e in cuts)
print(f"gaps shortened: {len(cuts)}, removed {removed:.1f}s -> new length {dur - removed:.1f}s")
json.dump(cuts, open(dst + ".cuts.json", "w"))
import os
if os.environ.get("CUTS_ONLY"):
    sys.exit()
if not cuts:
    subprocess.run(["cp", src, dst], check=True); sys.exit()

keep, t = [], 0.0
for s, e in cuts:
    keep.append((t, s)); t = e
keep.append((t, dur + 1))
expr = "+".join(f"between(t,{s:.3f},{e:.3f})" for s, e in keep)
open("trim_filter.txt", "w").write(
    f"[0:v]select='{expr}',setpts=N/FRAME_RATE/TB[v];[0:a]aselect='{expr}',asetpts=N/SR/TB[a]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter_complex_script", "trim_filter.txt",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst], check=True)
print("done", dst)
