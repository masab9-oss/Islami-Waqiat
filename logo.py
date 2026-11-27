"""Small round channel logos drawn with Pillow (nothing to download), put on every video."""
from PIL import Image, ImageDraw, ImageFont

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _font(size):
    try:
        return ImageFont.truetype(BOLD, size)
    except OSError:
        return ImageFont.load_default()


def _round(im, size):
    im = im.convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS))
    return im


def make_logo(channel, path, size=140):
    B = 800
    if channel == "hairat":
        im = Image.new("RGB", (B, B), (12, 28, 72))
        d = ImageDraw.Draw(im)
        d.ellipse((60, 60, B - 60, B - 60), fill=(18, 40, 100))
        d.text((B / 2, 330), "?", font=_font(420), fill=(255, 204, 0), anchor="mm")
        d.text((B / 2, 590), "HAIRAT", font=_font(120), fill=(255, 255, 255), anchor="mm")
        d.text((B / 2, 690), "FACTS", font=_font(70), fill=(255, 204, 0), anchor="mm")
    else:
        im = Image.new("RGB", (B, B), (10, 60, 40))
        d = ImageDraw.Draw(im)
        d.ellipse((20, 20, B - 20, B - 20), outline=(220, 180, 80), width=18)
        d.ellipse((250, 90, 550, 390), fill=(220, 180, 80))
        d.ellipse((320, 70, 600, 350), fill=(10, 60, 40))
        d.text((B / 2, 500), "ISLAMI", font=_font(120), fill=(240, 225, 180), anchor="mm")
        d.text((B / 2, 630), "WAQIAT", font=_font(120), fill=(220, 180, 80), anchor="mm")
    logo = _round(im, size)
    alpha = logo.getchannel("A").point(lambda a: int(a * 0.9))   # slightly see-through
    logo.putalpha(alpha)
    logo.save(path)
    return path


if __name__ == "__main__":
    make_logo("hairat", "hf.png")
    make_logo("islami", "iw.png")
