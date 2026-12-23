"""Asal Kahani Yeh Thi: make profile picture + banner (free FLUX), put Urdu title on banner, upload banner, set channel meta."""
import base64, io, json, os, sys
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, "long")]
import gen_pics, yt_upload as y
FONT = os.path.join(ROOT, "long", "assets", "fonts", "NotoNastaliqUrdu-Bold.ttf")
LOOK = "cinematic hand-painted anime film style, warm magical lighting, rich colors, no text, no letters, no watermark"

def gen(prompt, w, h, seed):
    r = gen_pics.cf("@cf/black-forest-labs/flux-2-klein-4b", multipart={"prompt": prompt, "width": str(w), "height": str(h), "seed": str(seed)})
    return Image.open(io.BytesIO(base64.b64decode(r["image"]))).convert("RGB")

def text(im, s, size, cy, color=(255, 236, 170)):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    d = ImageDraw.Draw(im)
    b = d.textbbox((0, 0), s, font=f, direction="rtl", stroke_width=max(4, size // 14))
    x = (im.width - (b[2] - b[0])) // 2 - b[0]
    y0 = cy - (b[3] - b[1]) // 2 - b[1]
    d.text((x, y0), s, font=f, fill=color, direction="rtl", stroke_width=max(4, size // 14), stroke_fill=(40, 20, 10))

if "--upload" not in sys.argv:
    p = gen("an old open storybook glowing with golden magical light, a small rabbit, a tortoise, a crow and a little shepherd boy stepping out of its pages, round centered composition, " + LOOK, 1024, 1024, 7)
    p.save(os.path.join(HERE, "profile_raw.jpg"), quality=92)
    pr = p.resize((800, 800), Image.LANCZOS)
    pr.save(os.path.join(HERE, "profile.png"))
    b = gen("a wide magical storybook landscape at golden sunset: a Pakistani village, a forest path with a rabbit and a tortoise, a shepherd boy with sheep on a hill, a crow on a clay pot, a palace in the far distance, soft glowing light in the middle, " + LOOK, 1536, 864, 11)
    b = b.resize((2560, 1440), Image.LANCZOS)
    # darken the centre band a little so the title reads well, then write the Urdu name in the safe area (1546x423)
    band = Image.new("L", b.size, 0)
    ImageDraw.Draw(band).rectangle([500, 540, 2060, 900], fill=120)
    band = band.filter(ImageFilter.GaussianBlur(60))
    b = Image.composite(Image.new("RGB", b.size, (10, 5, 0)), b, band)
    text(b, "اصل کہانی یہ تھی", 170, 670)
    ImageDraw.Draw(b).text((1280, 830), "Asal Kahani Yeh Thi", font=ImageFont.truetype("DejaVuSans-Bold.ttf", 64), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(40, 20, 10))
    b.save(os.path.join(HERE, "banner.jpg"), quality=90)
    print("made profile.png and banner.jpg")
else:
    y.CUR[0] = "kahani"
    tok = y.google_token("kahani")
    data = open(os.path.join(HERE, "banner.jpg"), "rb").read()
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/channelBanners/insert", params={"uploadType": "media"},
                      headers={"Authorization": "Bearer " + tok, "Content-Type": "image/jpeg"}, data=data, timeout=120)
    print("banner upload", r.status_code, r.text[:200])
    url = r.json()["url"]
    cid = y.CHANNELS["kahani"]
    g = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "brandingSettings", "id": cid},
                     headers={"Authorization": "Bearer " + tok}, timeout=30).json()
    bs = g["items"][0]["brandingSettings"]
    bs.setdefault("channel", {}).update(json.load(open(os.path.join(HERE, "channel_meta.json"), encoding="utf-8")))
    bs["channel"].pop("title", None)
    bs.setdefault("image", {})["bannerExternalUrl"] = url
    u = requests.put("https://www.googleapis.com/youtube/v3/channels", params={"part": "brandingSettings"},
                     headers={"Authorization": "Bearer " + tok}, json={"id": cid, "brandingSettings": bs}, timeout=30)
    print("channel update", u.status_code, u.text[:300])
    if u.status_code != 200:
        sys.exit(1)
