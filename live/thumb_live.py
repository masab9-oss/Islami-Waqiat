"""Live ka thumbnail (long/thumb.py wala andaaz): python live/thumb_live.py LAST_EP OUT.jpg"""
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "long"))
from thumb import pop, fit, font, W, H, WHITE, YELLOW  # noqa: E402


def line(d, t, f, y, fill, stroke=9):
    b = d.textbbox((0, 0), t, font=f, direction="rtl")
    x = (W - (b[2] - b[0])) // 2 - b[0]
    d.text((x + 6, y - b[1] + 8), t, font=f, fill=(0, 0, 0), direction="rtl", stroke_width=stroke + 1, stroke_fill=(0, 0, 0))
    d.text((x, y - b[1]), t, font=f, fill=fill, direction="rtl", stroke_width=stroke, stroke_fill=(0, 0, 0))
    return b[3] - b[1]


def make(last, out):
    im = pop(Image.open(os.path.join(HERE, "scene.jpg")).convert("RGB").resize((W, H)))
    d = ImageDraw.Draw(im)
    rows = [("ولادت سے مدینہ تک", WHITE), (f"{last} قسطیں ایک ساتھ", YELLOW)]
    f = fit([r[0] for r in rows], W - 120, int(H * 0.52))
    hs = [d.textbbox((0, 0), t, font=f, direction="rtl") for t, _ in rows]
    y = H - 34 - sum(b[3] - b[1] for b in hs)
    for t, c in rows:
        y += line(d, t, f, y, c)
    line(d, "سیرت النبی ﷺ", font(62), 18, WHITE, 6)
    im.save(out, "JPEG", quality=92)


if __name__ == "__main__":
    make(int(sys.argv[1]), sys.argv[2])
