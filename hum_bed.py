"""Soft vocal-only nasheed under the Islami Waqiat voice (real human voice, no instruments).

Recording: "Alhamdulillah (Vocal Only Nasheed)" by Jawad Syed / SyedsLife, CC BY 3.0
(Wikimedia Commons). Credit is written in every video description. A random part of the
3-minute nasheed is used each time, kept soft and a little muffled behind the narration.
"""
import os
import random
import subprocess
import urllib.request

URL = ("https://upload.wikimedia.org/wikipedia/commons/9/90/"
       "Jawad_Syed_-_Alhamdulilah_%28Vocal_Only_Nasheed%29.flac")
LENGTH = 189.0
CREDIT = 'Background nasheed: "Alhamdulillah (Vocal Only)" by Jawad Syed (CC BY 3.0)'
HERE = os.path.dirname(os.path.abspath(__file__))


def _get(path):
    if not os.path.exists(path) or os.path.getsize(path) < 1000000:
        req = urllib.request.Request(URL, headers={"User-Agent": "IslamiWaqiatVideoMaker/1.0"})
        open(path, "wb").write(urllib.request.urlopen(req, timeout=120).read())
    return path


def hum_bed(total, out):
    src = _get(os.path.join(HERE, "out", "nasheed.flac"))
    need = total + 1
    start = random.uniform(5, max(5.0, LENGTH - need - 5)) if need < LENGTH - 10 else 0
    loop = "-1" if need > LENGTH - start else "0"
    af = (f"lowpass=f=2200,highpass=f=90,aecho=0.8:0.5:60|140:0.25|0.15,"
          f"afade=t=in:d=2,afade=t=out:st={max(0.0, total - 2):.2f}:d=2,"
          "volume=0.28,aformat=channel_layouts=stereo")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", loop, "-ss", f"{start:.2f}", "-i", src,
                    "-t", f"{need:.2f}", "-af", af, "-ar", "44100", out], check=True)
