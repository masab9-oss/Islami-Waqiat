"""Seerah qist ka YouTube thumbnail: video ki ek tasveer (rang tez) + bari Urdu likhai (CTR ke liye).

long/epNN.json: "thumb_text" = 2-6 lafz Urdu, curiosity wala (sach ke mutabiq, koi jhoot/clickbait nahi).
  Do lines ke liye "|" lagao: pehli line safed, doosri peeli (jaise "سینے پر پتھر|زبان پر احد!").
  "thumb_at" = second (khali = video ka 30%).
Usage: python long/thumb.py NN VIDEO_OR_IMAGE_OR_URL OUT.jpg
"""
import json, os, subprocess, sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "fonts", "NotoNastaliqUrdu-Bold.ttf")
W, H = 1280, 720
YELLOW, WHITE = (255, 214, 10), (255, 255, 255)


def frame(src, at, out):
    if src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        Image.open(src).convert("RGB").resize((W, H)).save(out)
        return
    if at is None:
        at = best_at(src)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", src, "-frames:v", "1",
                    "-vf", f"scale={W}:{H}", out], check=True)


def score(im):
    """Rangeen, roshan, tez scene ko upar; Quran card / andheri / saada tasveer ko neeche."""
    sm = im.resize((160, 90))
    hsv = sm.convert("HSV")
    sat = sum(hsv.getchannel(1).get_flattened_data()) / (160 * 90)
    lum = list(sm.convert("L").get_flattened_data())
    mean = sum(lum) / len(lum)
    std = (sum((v - mean) ** 2 for v in lum) / len(lum)) ** 0.5
    edges = sum(sm.convert("L").filter(ImageFilter.FIND_EDGES).get_flattened_data()) / len(lum)
    dark = sum(v < 35 for v in lum) / len(lum)
    return sat * 0.6 + std + edges * 1.5 - dark * 120 - max(0, 70 - mean) * 1.5


def best_at(src, n=18):
    """Video ke 10%-80% hisse se n frames, sab se behtar scene wala second."""
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "csv=p=0", src], capture_output=True, text=True, check=True).stdout)
    best = (None, round(d * 0.3, 1))
    for i in range(n):
        at = round(d * (0.1 + 0.7 * i / (n - 1)), 1)
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(at), "-i", src, "-frames:v", "1",
                            "-vf", "scale=320:180", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if r.returncode or not r.stdout:
            continue
        import io
        sc = score(Image.open(io.BytesIO(r.stdout)).convert("RGB"))
        if best[0] is None or sc > best[0]:
            best = (sc, at)
    print("thumbnail frame:", best[1], "s, score", best[0])
    return best[1]


def font(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def fit(lines, max_w, max_h, size=200):
    while size > 50:
        f = font(size)
        bbs = [f.getbbox(t, direction="rtl") for t in lines]
        if max(b[2] - b[0] for b in bbs) <= max_w and sum(b[3] - b[1] for b in bbs) <= max_h:
            return f
        size -= 6
    return font(size)


def pop(im):
    """Scene ko chhote phone thumbnail par bhi wazeh banao: contrast, rang, roshni, kinaron par andhera."""
    im = ImageEnhance.Contrast(im).enhance(1.3)
    im = ImageEnhance.Color(im).enhance(1.45)
    im = ImageEnhance.Brightness(im).enhance(1.12)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=3))
    # garam (sunehri) rang, seerat ke mahol ke mutabiq
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.06)))
    b = b.point(lambda v: int(v * 0.9))
    im = Image.merge("RGB", (r, g, b))
    # vignette + neeche dark gradient (subtitle line chhupane aur likhai ubharne ke liye)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for i in range(60):
        md.rectangle([i * 3, i * 2, W - i * 3, H - i * 2], outline=int(120 * (1 - i / 60)))
    for y in range(int(H * 0.38), H):
        md.line([(0, y), (W, y)], fill=max(mask.getpixel((W // 2, y)), int(240 * min(1, (y - H * 0.38) / (H * 0.32)))))
    return Image.composite(Image.new("RGB", (W, H), (5, 5, 5)), im, mask)


def make(ep, src, out):
    meta = json.load(open(os.path.join(HERE, f"ep{ep}.json"), encoding="utf-8"))
    lines = [t.strip() for t in meta["thumb_text"].split("|") if t.strip()]
    tmp = out + ".frame.png"
    frame(src, meta.get("thumb_at"), tmp)
    im = pop(Image.open(tmp).convert("RGB").resize((W, H)))
    os.remove(tmp)
    d = ImageDraw.Draw(im)
    f = fit(lines, W - 70, int(H * 0.56))
    colors = [YELLOW] if len(lines) == 1 else [WHITE] + [YELLOW] * (len(lines) - 1)
    bbs = [d.textbbox((0, 0), t, font=f, direction="rtl") for t in lines]
    gap = -int(f.size * 0.1)  # Nastaliq ke bbox mein khali jagah zyada hoti hai
    y = H - 28 - sum(b[3] - b[1] for b in bbs) - gap * (len(lines) - 1)
    for t, bb, c in zip(lines, bbs, colors):
        x = (W - (bb[2] - bb[0])) // 2 - bb[0]
        # saaya + mota kala kinara
        d.text((x + 6, y - bb[1] + 8), t, font=f, fill=(0, 0, 0), direction="rtl", stroke_width=10, stroke_fill=(0, 0, 0))
        d.text((x, y - bb[1]), t, font=f, fill=c, direction="rtl", stroke_width=9, stroke_fill=(0, 0, 0))
        y += bb[3] - bb[1] + gap
    # upar daayen chhota label: قسط N (laal) + سیرت النبی ﷺ
    lab, lf = f"قسط {int(ep)}", font(44)
    lb = d.textbbox((0, 0), lab, font=lf, direction="rtl")
    lw, lh = lb[2] - lb[0], lb[3] - lb[1]
    x1 = W - 26
    d.rounded_rectangle([x1 - lw - 40, 22, x1, 22 + lh + 34], radius=12, fill=(200, 20, 30))
    d.text((x1 - lw - 20 - lb[0], 22 + 17 - lb[1]), lab, font=lf, fill="white", direction="rtl")
    s, sf = "سیرت النبی ﷺ", font(40)
    sb = d.textbbox((0, 0), s, font=sf, direction="rtl")
    sx = x1 - lw - 60 - (sb[2] - sb[0])
    d.text((sx - sb[0], 22 + (lh + 34 - (sb[3] - sb[1])) // 2 - sb[1]), s, font=sf, fill="white",
           direction="rtl", stroke_width=4, stroke_fill=(0, 0, 0))
    im.save(out, "JPEG", quality=92)
    print("thumbnail:", out, os.path.getsize(out))


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2], sys.argv[3])
