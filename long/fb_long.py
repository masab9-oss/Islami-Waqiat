#!/usr/bin/env python3
"""Poori Seerah qist ka Facebook version (15 Dec): FB ab har page video ko Reel ki tarah dikhata hai,
16:9 wali qist par "aspect ratio" warning aur kala pehla frame aaya. Is liye:
9:16 frame, peeche dhundla bg, tasveer bari (zoom), upar qist ka naam, pehla kala second chhor kar.
python long/fb_long.py <in.mp4> <out.mp4> <qist_no> [title]
"""
import subprocess, sys

src, out, ep = sys.argv[1], sys.argv[2], int(sys.argv[3])
title = (sys.argv[4] if len(sys.argv) > 4 else "").replace("'", "").replace(":", " ").replace("%", "")
font = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans:bold"], capture_output=True, text=True).stdout.strip()
lines, cur = [], ""
for w in title.split():
    if len(cur) + len(w) + 1 > 26 and cur:
        lines.append(cur); cur = w
    else:
        cur = (cur + " " + w).strip()
if cur:
    lines.append(cur)
txt = "".join(f"drawtext=fontfile='{font}':text='{l}':fontsize=70:fontcolor=yellow:x=(w-text_w)/2:y={270 + i * 90}:borderw=6:bordercolor=black,"
              for i, l in enumerate(lines[:3]))
vf = ("[0:v]split[a][b];"
      "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.2[bg];"
      "[b]scale=1600:-2,crop=1080:ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+80,"
      + txt +
      f"drawtext=fontfile='{font}':text='Seerat un Nabi  -  Qist {ep}':fontsize=50:fontcolor=white:x=(w-text_w)/2:y=170:borderw=4:bordercolor=black,"
      # 24 Dec: qist 13 ka pehla frame andhera tha (YAVG 25) -> FB jaanch fail, Telegram baar baar. Pehle 1.5 s
      # thoda roshan, phir aahista asal roshni (picture wahi).
      "eq=brightness='0.16*max(0\\,1-t/1.5)':eval=frame")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.2", "-i", src, "-filter_complex", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-r", "30",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
print("fb long ready", out)
