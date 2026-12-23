"""Sher Ki Adalat: profile picture + banner from the video's own pictures (no AI calls)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(os.path.dirname(H), "machhar")
FONT = os.path.join(H, "..", "..", "..", "long", "assets", "fonts", "NotoNastaliqUrdu-Bold.ttf")
im = lambda n: Image.open(os.path.join(P, n + ".jpg")).convert("RGB")
# profile: the judge with his gavel
im("judge_gavel").crop((14, 20, 754, 760)).resize((800, 800), Image.LANCZOS).save(os.path.join(H, "profile.png"))
# banner 2560x1440; phones show only the middle 1546x423 (x 507-2053, y 508-931): faces must sit there
B = Image.new("RGB", (2560, 1440), (40, 20, 10))
panels = [("man_angry", 0.33, 512), ("judge_point", 0.36, 512), ("court_wide", 0.30, 512), ("mos_cry", 0.33, 512), ("begum", 0.31, 512)]
x = 0
for n, fy, w in panels:
    a = im(n); s = 1500 / a.height if n != "begum" else 2300 / a.height
    a = a.resize((int(a.width * s), int(a.height * s)), Image.LANCZOS)
    top = min(max(int(a.height * fy) - 720, 0), a.height - 1440); left = (a.width - w) // 2
    if n == "begum": left += 60
    c = a.crop((left, top, left + w, top + 1440))
    down = 130 if n in ("man_angry", "judge_point", "mos_cry") else 0      # move the face into the phone band; mirror fills the top
    B.paste(c, (x, down))
    if down:
        B.paste(c.crop((0, 0, w, down)).transpose(Image.FLIP_TOP_BOTTOM), (x, 0))
    x += w
d = ImageDraw.Draw(B)
for k in range(1, 5): d.line([(512 * k, 0), (512 * k, 1440)], fill=(212, 160, 60), width=8)
d.rounded_rectangle([960, 540, 1600, 900], 40, fill=(60, 28, 12), outline=(255, 211, 77), width=8)
f = ImageFont.truetype(FONT, 104, layout_engine=ImageFont.Layout.RAQM)
s = "شیر کی عدالت"; b = d.textbbox((0, 0), s, font=f, direction="rtl")
d.text((1280 - (b[0] + b[2]) / 2, 680 - (b[1] + b[3]) / 2), s, font=f, fill=(255, 224, 138), direction="rtl")
d.text((1280, 838), "Mujrim kaun? Faisla aap ka!", font=ImageFont.truetype("DejaVuSans-Bold.ttf", 36), fill="white", anchor="mm")
B.save(os.path.join(H, "banner.jpg"), quality=90)
if len(sys.argv) > 1:
    t = Image.new("RGB", (1280, 1150)); t.paste(B.resize((1280, 720)), (0, 0)); t.paste(B.crop((507, 508, 2053, 931)).resize((940, 257)), (0, 730))
    t.paste(Image.open(os.path.join(H, "profile.png")).resize((320, 320)), (950, 730)); t.save(sys.argv[1], quality=88)
