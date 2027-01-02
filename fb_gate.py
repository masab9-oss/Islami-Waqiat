#!/usr/bin/env python3
"""PAKKI JAANCH har Facebook/Instagram video se pehle (Masab 15 Dec: "issues limiting performance" dobara na aaye).
Fail = post NAHI hogi, Telegram par wajah.
 - khari 9:16 (width/height 0.55-0.58), kam az kam 720x1280
 - awaz ho
 - pehla frame kala na ho (aur shuru ke 1 s mein kala hissa nahi)
 - caption 10-400 harf
29 Dec (Masab), chaaron Facebook pages ke 5 usool:
 - video 40 s se lambi nahi (MAX_S)
 - caption: YouTube link nahi, sirf EK sawal, keywords wali line ("a | b | c"), 2-3 hashtags
 - (pehle 2 s mein bara sawal: qcard.py / long/fb_clip.py; AI label: is_ai_generated; roz ki tadaad: fb_calendar.py)
python fb_gate.py <video.mp4> <caption_file>   -> exit 0 ok, 1 fail (wajah stdout par)
"""
import json, re, subprocess, sys

MAX_S = 41.0      # 40 s + rounding
FULL_S = 90.0     # 2 Jan (Masab): the Kahani Ghar series go on "Us Din Kya Hua Tha" as they are on Instagram; 90 s = limit of Facebook's Reels API


def caption_check(c):
    bad, tags, text = [], set(re.findall(r"#\w+", c)), re.sub(r"#\w+", "", c)
    if re.search(r"https?://|youtu\.?be|www\.", c, re.I):
        bad.append("caption mein link hai")
    if len(re.findall(r"[؟?]+", text)) != 1:
        bad.append(f"caption mein {len(re.findall(r'[؟?]+', text))} sawal (sirf 1 hona chahiye)")
    if not 2 <= len(tags) <= 3:
        bad.append(f"{len(tags)} hashtags (2-3 hone chahiye)")
    if "|" not in text:
        bad.append("keywords wali line nahi")
    return bad


def check(video, caption, strict=True, full=False):      # strict=False: only reels made before 29 Dec, still in the Instagram queue
    bad = caption_check(caption) if strict else []
    try:
        j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height:format=duration", "-of", "json", video]))
    except Exception as e:
        return [f"video parhi nahi ja saki: {e}"]
    sec = float((j.get("format") or {}).get("duration") or 0)
    if strict and sec > (FULL_S if full else MAX_S):
        bad.append(f"video {sec:.0f} s lambi (" + ("90 s tak" if full else "30-40 s") + " honi chahiye)")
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
