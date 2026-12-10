"""Seerah qist ka YouTube thumbnail: video ki ek tasveer + bari Urdu likhai.

long/epNN.json: "thumb_text" (2-4 lafz, Urdu) aur "thumb_at" (second; khali = video ka 30%).
Usage: python long/thumb.py NN VIDEO_OR_URL OUT.jpg
"""
import json, os, subprocess, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "fonts", "NotoNastaliqUrdu-Bold.ttf")
W, H = 1280, 720


def frame(src, at, out):
    if at is None:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                  "-of", "csv=p=0", src], capture_output=True, text=True, check=True).stdout)
        at = round(d * 0.3, 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", src, "-frames:v", "1",
                    "-vf", f"scale={W}:{H}", out], check=True)


def fit(text, max_w, size):
    while size > 40:
        f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        if f.getbbox(text, direction="rtl")[2] <= max_w:
            return f
        size -= 6
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def make(ep, src, out):
    meta = json.load(open(os.path.join(HERE, f"ep{ep}.json"), encoding="utf-8"))
    text = meta["thumb_text"]
    tmp = out + ".frame.png"
    frame(src, meta.get("thumb_at"), tmp)
    im = Image.open(tmp).convert("RGB")
    os.remove(tmp)
    # neeche wali subtitle line chhupane ke liye neeche ka hissa dark gradient
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(H):
        if y > H * 0.42:
            sd.line([(0, y), (W, y)], fill=int(235 * min(1, (y - H * 0.42) / (H * 0.3))))
    im = Image.composite(Image.new("RGB", (W, H), (8, 8, 8)), im, shade)
    d = ImageDraw.Draw(im)
    f = fit(text, W - 90, 150)
    bb = d.textbbox((0, 0), text, font=f, direction="rtl")
    x = (W - (bb[2] - bb[0])) // 2 - bb[0]
    y = H - 70 - bb[3]
    d.text((x, y), text, font=f, fill=(255, 214, 10), direction="rtl",
           stroke_width=7, stroke_fill=(0, 0, 0))
    # upar chhota label: سیرت النبی ﷺ | قسط N
    lab = f"سیرت النبی ﷺ  |  قسط {int(ep)}"
    lf = ImageFont.truetype(FONT, 46, layout_engine=ImageFont.Layout.RAQM)
    lb = d.textbbox((0, 0), lab, font=lf, direction="rtl")
    lw, lh = lb[2] - lb[0], lb[3] - lb[1]
    d.rounded_rectangle([W - lw - 70, 22, W - 28, 22 + lh + 44], radius=14, fill=(14, 80, 40))
    d.text((W - lw - 49 - lb[0], 22 + 22 - lb[1]), lab, font=lf, fill="white", direction="rtl")
    im.save(out, "JPEG", quality=90)
    print("thumbnail:", out, os.path.getsize(out))


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2], sys.argv[3])
