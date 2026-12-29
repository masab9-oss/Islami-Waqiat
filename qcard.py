"""Big question on screen for the first 2.4 s of every Facebook reel (Masab 29 Dec).
    python3 qcard.py IN.mp4 OUT.mp4 Y ur|ro "row 1" "row 2"      Y = centre of the card in pixels (of 1920)"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = {True: HERE + "/long/assets/fonts/NotoNastaliqUrdu-Bold.ttf", False: "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"}


def fit(rows, urdu, size, width):
    kw = {"direction": "rtl"} if urdu else {}
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while True:
        f = ImageFont.truetype(FONT[urdu], size, layout_engine=ImageFont.Layout.RAQM)
        bb = [d.textbbox((0, 0), r, font=f, stroke_width=5, **kw) for r in rows]
        if max(b[2] - b[0] for b in bb) <= width:
            return f, bb, kw
        size -= 4


def draw(rows, out, urdu, size, pad, box):
    f, bb, kw = fit(rows, urdu, size, 920); gap = 14 if urdu else 34
    h = sum(b[3] - b[1] for b in bb) + gap * (len(rows) - 1) + 2 * pad
    im = Image.new("RGBA", (1040, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle([4, 4, 1035, h - 5], 44, fill=(110, 14, 14, 242), outline=(255, 221, 64, 255), width=9)
    y = pad
    for r, b in zip(rows, bb):
        d.text(((1040 - (b[2] - b[0])) / 2 - b[0], y - b[1]), r, font=f, fill=(255, 229, 80), stroke_width=5, stroke_fill=(20, 8, 4), **kw)
        y += b[3] - b[1] + gap
    im.save(out); return h


def card(rows, out, urdu):
    return draw(rows, out, urdu, 132 if urdu else 118, 45, True)


def line(rows, out, urdu):          # the same question, smaller, for the rest of the clip
    return draw([" ".join(rows)], out, urdu, 78 if urdu else 62, 14, False)


def put(src, out, y, urdu, rows):
    png = out + ".q.png"; h = card(rows, png, urdu)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-i", png, "-filter_complex", f"[0:v][1:v]overlay=(W-w)/2:{int(y - h / 2)}:enable='lt(t,2.4)'[v]",
                    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    os.remove(png)


if __name__ == "__main__":
    put(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4] == "ur", sys.argv[5:])
