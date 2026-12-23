"""Us Din Kya Hua Tha: profile picture + banner from the story pictures we already have (no picture limit used)."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PICS = os.path.join(ROOT, "kahani", "pics")
URDU = os.path.join(ROOT, "long", "assets", "fonts", "NotoNastaliqUrdu-Bold.ttf")
INK, GOLD = (40, 20, 10), (255, 226, 150)


def pic(name):
    return Image.open(os.path.join(PICS, name)).convert("RGB")


def urdu(im, s, size, cx, cy, fill, stroke):
    f = ImageFont.truetype(URDU, size, layout_engine=ImageFont.Layout.RAQM)
    d = ImageDraw.Draw(im)
    b = d.textbbox((0, 0), s, font=f, direction="rtl", stroke_width=stroke)
    d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), s, font=f, fill=fill, direction="rtl", stroke_width=stroke, stroke_fill=INK)


def profile():
    im = pic("ammi1/p08_0.jpg").crop((0, 300, 736, 1036)).resize((800, 800), Image.LANCZOS)
    urdu(im, "؟", 300, 330, 300, (150, 20, 20), 0)
    im.save(os.path.join(HERE, "profile.png"))


def person(bg, name, scale, eyes, at):
    """Put a person in the banner: source point `eyes` lands on `at`, edges fade into the background."""
    im = pic(name)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rectangle([110, 110, im.width - 110, im.height + 200], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(50))
    bg.paste(im, (round(at[0] - eyes[0] * scale), round(at[1] - eyes[1] * scale)), m)


def banner():
    W, H = 2560, 1440                                      # phones show only the middle 1546 x 423, so faces and title sit there
    bg = pic("ammi3/p14.jpg").crop((0, 0, 736, 414)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (15, 6, 2)), 0.45)
    person(bg, "ammi1/p00.jpg", 1.2, (330, 400), (680, 735))
    person(bg, "ammi1/p11.jpg", 1.2, (400, 300), (1900, 690))
    dark = Image.new("L", (W, H), 0)
    ImageDraw.Draw(dark).rectangle([800, 500, 1760, 940], fill=130)
    bg = Image.composite(Image.new("RGB", (W, H), (12, 5, 0)), bg, dark.filter(ImageFilter.GaussianBlur(90)))
    urdu(bg, "اُس دن کیا ہوا تھا", 118, W // 2, 672, GOLD, 5)
    f = ImageFont.truetype("DejaVuSans-Bold.ttf", 54)
    ImageDraw.Draw(bg).text((W // 2, 856), "Us Din Kya Hua Tha", font=f, fill="white", anchor="mm", stroke_width=4, stroke_fill=INK)
    bg.save(os.path.join(HERE, "banner.jpg"), quality=90)


if __name__ == "__main__":
    profile()
    banner()
