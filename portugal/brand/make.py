"""Profile picture and banner of Portugal Adormecido: a village asleep between night hills."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = os.path.dirname(os.path.abspath(__file__))


def font(n, s, w):
    f = ImageFont.truetype(f"{D}/{n}.ttf", s); f.set_variation_by_axes([w]); return f


def scene(w, h, base, moon, vill, sc, seed=4):
    rnd = random.Random(seed); im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = min(1, y / (h * base)); d.line((0, y, w, y), fill=tuple(int(a + (b - a) * t ** 1.4) for a, b in zip((13, 27, 42), (62, 98, 108))))
    for _ in range(int(w * h / 26000)):
        x, y, r = rnd.random() * w, rnd.random() * h * base * .7, rnd.choice((1, 1, 2)) * sc; d.ellipse((x - r, y - r, x + r, y + r), fill=(190, 206, 206))
    mx, my, mr = moon; g = Image.new("L", (w, h)); ImageDraw.Draw(g).ellipse((mx - mr * 1.7, my - mr * 1.7, mx + mr * 1.7, my + mr * 1.7), fill=90)
    im.paste((240, 214, 150), mask=g.filter(ImageFilter.GaussianBlur(mr * .6))); d = ImageDraw.Draw(im); d.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(246, 226, 172))

    def hill(y0, amp, ph, col, f):
        fn = lambda x: y0 + amp * (math.sin(x / w * f + ph) + .45 * math.sin(x / w * f * 2.3 + ph * 2)); d.polygon([(0, h)] + [(x, fn(x)) for x in range(0, w + 8, 8)] + [(w, h)], fill=col); return fn
    hill(h * (base - .06), h * .05, 1.0, (45, 78, 90), 7); hill(h * (base + .03), h * .05, 2.7, (31, 58, 70), 6); fn = hill(h * (base + .15), h * .035, .4, (20, 40, 51), 5)
    vx, span, rows = vill
    for r in range(rows):
        n = span - r
        for i in range(n):
            s = 46 * sc * (.85 + .3 * rnd.random()); x = vx + (i - (n - 1) / 2) * 58 * sc + rnd.uniform(-5, 5) * sc; y = fn(x) + (rows - r) * -30 * sc + 46 * sc
            if r == rows - 1 and i == n // 2:                       # church
                d.rectangle((x - 15 * sc, y - 96 * sc, x + 15 * sc, y), fill=(236, 226, 204)); d.polygon([(x - 19 * sc, y - 96 * sc), (x + 19 * sc, y - 96 * sc), (x, y - 134 * sc)], fill=(150, 62, 44))
                d.rectangle((x - 5 * sc, y - 80 * sc, x + 5 * sc, y - 62 * sc), fill=(40, 52, 60)); continue
            d.rectangle((x - s / 2, y - s * .62, x + s / 2, y + 60 * sc), fill=rnd.choice([(206, 194, 170), (184, 172, 150), (222, 212, 190)])); d.polygon([(x - s * .6, y - s * .62), (x + s * .6, y - s * .62), (x, y - s * 1.05)], fill=rnd.choice([(150, 62, 44), (130, 54, 40)]))
            if rnd.random() < .5:
                d.rectangle((x - 6 * sc, y - s * .4, x + 6 * sc, y - s * .4 + 14 * sc), fill=(255, 206, 104))
    ph = h * (base + .2); d.polygon([(0, h)] + [(x, h * (base + .235) + h * .03 * math.sin(x / w * 6 + 1.9)) for x in range(0, w + 8, 8)] + [(w, h)], fill=(11, 24, 32)); return im


p = scene(1600, 1600, .56, (1060, 470, 190), (800, 11, 4), 2.1).resize((800, 800), Image.LANCZOS); p.save(D + "/profile.png")
b = scene(2560, 1440, .50, (1880, 545, 62), (1700, 10, 4), 1.1); d = ImageDraw.Draw(b)
d.text((560, 548), "PORTUGAL", font=font("title", 54, 500), fill=(230, 196, 124)); d.text((556, 600), "Adormecido", font=font("title", 128, 700), fill="white")
d.text((562, 780), "Aldeias, histórias e memórias de um país por contar", font=font("text", 36, 500), fill=(214, 224, 222)); b.save(D + "/banner.jpg", quality=92)
s = Image.new("RGB", (1500, 900)); s.paste(b.resize((1500, 844)), (0, 0)); s.paste(p.resize((260, 260)), (20, 20)); ImageDraw.Draw(s).rectangle((1500 * 507 / 2560, 844 * 508 / 1440, 1500 * 2053 / 2560, 844 * 931 / 1440), outline="red"); s.save("/tmp/brand.jpg")
