"""Cut a 15 s preview around each track's drop (6 s before, 9 s after) -> spacefacts/out/prev_N.mp3"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit2  # noqa: E402

os.makedirs(edit2.OUT, exist_ok=True)
for i, url in enumerate(sys.argv[1:], 1):
    f = os.path.join(edit2.OUT, f"t{i}.mp3")
    subprocess.run(["curl", "-sL", "--retry", "3", "-o", f, url], check=True)
    drop, _ = edit2.analyse(f)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, drop - 6):.2f}", "-i", f, "-t", "15",
                    "-af", "afade=t=out:st=14.5:d=0.5", "-b:a", "128k", os.path.join(edit2.OUT, f"prev_{i}.mp3")], check=True)
    print(i, url, "drop", round(drop, 2))
