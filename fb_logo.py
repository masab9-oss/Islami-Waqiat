#!/usr/bin/env python3
"""Facebook copy of a short: SAME video, only the round logo (top-left) says
"ISLAMIC REELS" instead of "ISLAMI WAQIAT". Pictures, timing, subtitles and
audio stay exactly as they are (audio is copied, not re-encoded).

python fb_logo.py <in.mp4> <out.mp4>
make.py puts the 140px logo at x=40,y=140. A slightly bigger (146px), fully
opaque new logo is placed on the same centre so the old one is fully covered.
"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SIZE, X, Y = 146, 37, 137


def font(n):
    try:
        return ImageFont.truetype(BOLD, n)
    except OSError:
        return ImageFont.load_default()


def reels_logo(path, size=SIZE):
    B = 800
    im = Image.new("RGB", (B, B), (10, 60, 40))
    d = ImageDraw.Draw(im)
    d.ellipse((20, 20, B - 20, B - 20), outline=(220, 180, 80), width=18)
    d.ellipse((250, 90, 550, 390), fill=(220, 180, 80))      # same crescent as before
    d.ellipse((320, 70, 600, 350), fill=(10, 60, 40))
    d.text((B / 2, 500), "ISLAMIC", font=font(112), fill=(240, 225, 180), anchor="mm")
    d.text((B / 2, 630), "REELS", font=font(120), fill=(220, 180, 80), anchor="mm")
    im = im.convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS))
    im.save(path)
    return path


def main(src, dst):
    logo = reels_logo(os.path.join(os.path.dirname(os.path.abspath(dst)), "fb_logo.png"))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-i", logo,
        "-filter_complex", f"[1:v]format=rgba[lg];[0:v][lg]overlay={X}:{Y}[v]",
        "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst], check=True)
    probe = lambda f: subprocess.check_output(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
        "-show_entries", "stream=nb_read_packets:format=duration", "-of", "csv=p=0", f]).decode().split()
    a, b = probe(src), probe(dst)
    print("original", a, "facebook copy", b)
    if a[0] != b[0]:
        raise SystemExit("frame count changed, not using the Facebook copy")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
