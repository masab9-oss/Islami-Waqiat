#!/usr/bin/env python3
"""PAKKI JAANCH har Facebook/Instagram video se pehle (Masab 15 Dec: "issues limiting performance" dobara na aaye).
Fail = post NAHI hogi, Telegram par wajah.
 - khari 9:16 (width/height 0.55-0.58), kam az kam 720x1280
 - awaz ho
 - pehla frame kala na ho (aur shuru ke 1 s mein kala hissa nahi)
 - caption 10-400 harf
python fb_gate.py <video.mp4> <caption_file>   -> exit 0 ok, 1 fail (wajah stdout par)
"""
import json, re, subprocess, sys


def check(video, caption):
    bad = []
    try:
        j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height", "-of", "json", video]))
    except Exception as e:
        return [f"video parhi nahi ja saki: {e}"]
    v = [s for s in j.get("streams", []) if s.get("codec_type") == "video"]
    a = [s for s in j.get("streams", []) if s.get("codec_type") == "audio"]
    if not v:
        return ["video stream nahi"]
    w, h = int(v[0]["width"]), int(v[0]["height"])
    if not (0.55 <= w / h <= 0.58):
        bad.append(f"shakal 9:16 nahi ({w}x{h})")
    if w < 720 or h < 1280:
        bad.append(f"resolution kam ({w}x{h}, kam az kam 720x1280)")
    if not a:
        bad.append("awaz nahi")
    r = subprocess.run(["ffmpeg", "-v", "info", "-t", "1.0", "-i", video, "-vf",
                        "blackdetect=d=0.1:pic_th=0.90,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    if "black_start" in r.stderr:
        bad.append("shuru mein kala hissa")
    y = [float(x) for x in re.findall(r"YAVG=([0-9.]+)", r.stderr)]
    if y and y[0] < 30:
        bad.append(f"pehla frame bohat andhera (YAVG {y[0]:.0f})")
    n = len(caption.strip())
    if not 10 <= n <= 400:
        bad.append(f"caption {n} harf (10-400 hona chahiye)")
    return bad


if __name__ == "__main__":
    bad = check(sys.argv[1], open(sys.argv[2], encoding="utf-8").read())
    print("OK" if not bad else "FAIL: " + "; ".join(bad))
    sys.exit(1 if bad else 0)
