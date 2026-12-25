"""Channel banner from ai/b1.jpg; text and tower stay inside the part that phones show (x 507-2053, y 508-931)."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = os.path.dirname(os.path.abspath(__file__))


def font(n, s, w):
    f = ImageFont.truetype(f"{D}/{n}.ttf", s); f.set_variation_by_axes([w]); return f


im = Image.open(D + "/ai/b1.jpg").convert("RGB").resize((2816, 1580), Image.LANCZOS).crop((256, 0, 2816, 1440))
T = [("PORTUGAL", 58, 524, (232, 198, 128), 500, "title"), ("Adormecido", 142, 578, (255, 255, 255), 700, "title"), ("Aldeias, histórias e memórias", 38, 770, (232, 238, 240), 500, "text"), ("de um país por contar", 38, 820, (232, 238, 240), 500, "text")]
sh = Image.new("L", im.size); d = ImageDraw.Draw(sh)
for t, s, y, c, w, n in T:
    d.text((560, y), t, font=font(n, s, w), fill=190, stroke_width=6)
im.paste((4, 10, 24), mask=sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im)
for t, s, y, c, w, n in T:
    d.text((560, y), t, font=font(n, s, w), fill=c)
im.save(D + "/banner.jpg", quality=93)
if __name__ == "__main__":
    im.crop((507, 508, 2053, 931)).save("/tmp/phone.jpg"); im.resize((1280, 720)).save("/tmp/full.jpg")
