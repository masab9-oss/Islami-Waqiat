"""Thumbnail: plan["thumb"] = {"v": visual, "text": [line, big line], "x": 0..1 crop, "side": "l"|"r"}"""
import json, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
sys.argv = [sys.argv[0], sys.argv[1]]
D = __file__.rsplit("/", 1)[0]; N = sys.argv[1]; P = json.load(open(f"{D}/plan/{N}.json")); T = P["thumb"]; v = T["v"]
p = f"{D}/assets/{N}/" + (f"ai_{v[2:]}.jpg" if v[0] == "a" else v[2:].replace(":", "_") + ".jpg"); im = Image.open(p).convert("RGB")
if T.get("pad"):                                          # room above the subject for the big words
    q = round(T["pad"] * im.height / 720); b = Image.new("RGB", (im.width, im.height)); b.paste(im.crop((0, 0, im.width, q)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(im.height / 45)), (0, 0)); b.paste(im, (0, q)); im = b
r = max(1280 / im.width, 720 / im.height) * T.get("zoom", 1); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
x, y = int((im.width - 1280) * T.get("x", .5)), int((im.height - 720) * T.get("y", .45)); im = im.crop((x, y, x + 1280, y + 720))
im = im.point([int(255 * (i / 255) ** T.get("gamma", 1)) for i in range(256)] * 3); im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.12); left = T.get("side", "l") == "l"
top = T.get("style") == "top"          # winning look: huge name at the top, red strip under it
if top:
    left = True
g = Image.new("L", (1280, 1)); g.putdata([int(240 * max(0, 1 - (i if left else 1279 - i) / 820) ** 1.4) for i in range(1280)]); im.paste((8, 18, 24), mask=g.resize((1280, 720)) if not top else Image.linear_gradient("L").rotate(180).resize((1280, 420)).point(lambda v: int(v * .8)).crop((0, 0, 1280, 720))); d = ImageDraw.Draw(im)


def font(s):
    f = ImageFont.truetype(f"{D}/brand/text.ttf", s); f.set_variation_by_axes([900]); return f


if top:
    s = 260
    while d.textlength(T["text"][0], font=font(s)) > 1200:
        s -= 4
    f = font(s); d.text((640, T.get("ty", 24)), T["text"][0], font=f, fill="white", anchor="ma", stroke_width=9, stroke_fill=(6, 14, 18)); y = T.get("ty", 24) + int(s * 1.12); g = font(62); w = d.textlength(T["text"][1], font=g)
    d.rectangle((640 - w / 2 - 34, y, 640 + w / 2 + 34, y + 88), fill=(200, 30, 26)); d.text((640, y + 44), T["text"][1], font=g, fill="white", anchor="mm")
    im.save(f"{D}/out/{N}_thumb.jpg", quality=90); sys.exit()
y = T.get("ty", max(40, 360 - 75 * len(T["text"])))
for i, t in enumerate(T["text"]):
    s = 150
    while d.textlength(t, font=font(s)) > 720:
        s -= 4
    f = font(s); w = d.textlength(t, font=f); d.text((50 if left else 1230 - w, y), t, font=f, fill=(255, 205, 70) if i == T.get("gold", 1) else "white", stroke_width=6, stroke_fill=(6, 14, 18)); y += int(s * 1.02)
im.save(f"{D}/out/{N}_thumb.jpg", quality=90)
