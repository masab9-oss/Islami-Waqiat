"""Cut a short test clip from an already built kahani video (no new voice or pictures).

python kahani/cut_short.py probe VIDEO          -> prints silences + a frame sheet (base64) with times
python kahani/cut_short.py make VIDEO START END "HOOK TEXT" OUT
"""
import base64, io, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "long/assets/fonts/NotoNastaliqUrdu-Bold.ttf")


def probe(v):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "silencedetect=n=-35dB:d=0.35", "-f", "null", "-"],
                       capture_output=True, text=True)
    print("SIL", " ".join(re.findall(r"silence_(?:start|end): ([\d.]+)", r.stderr)))
    dur = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr).groups()[2]) + 60 * int(re.search(r"Duration: \d+:(\d+)", r.stderr).group(1))
    tiles = []
    t = 0.5
    while t < dur:
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", "scale=120:213", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True)
        if p.stdout:
            im = Image.open(io.BytesIO(p.stdout)).convert("RGB")
            ImageDraw.Draw(im).text((3, 3), f"{t:.0f}", fill="yellow")
            tiles.append(im)
        t += 3
    cols = 12
    S = Image.new("RGB", (cols * 120, ((len(tiles) + cols - 1) // cols) * 213))
    for i, im in enumerate(tiles):
        S.paste(im, ((i % cols) * 120, (i // cols) * 213))
    b = io.BytesIO(); S.save(b, "JPEG", quality=70)
    print("SHEET>>>" + base64.b64encode(b.getvalue()).decode() + "<<<SHEET")


def hook_png(text, w, h, path):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, int(w * 0.085), layout_engine=ImageFont.Layout.RAQM)
    box = d.textbbox((0, 0), text, font=f, direction="rtl", language="ur")
    tw, th = box[2] - box[0], box[3] - box[1]
    x, y = (w - tw) // 2, int(h * 0.16)
    d.rounded_rectangle((x - 40, y - 30, x + tw + 40, y + th + 60), 30, fill=(0, 0, 0, 170))
    d.text((x - box[0], y - box[1]), text, font=f, fill=(255, 225, 90, 255), direction="rtl", language="ur",
           stroke_width=4, stroke_fill=(0, 0, 0, 255))
    im.save(path)


def snap(v, t, win=1.2):
    """move a cut to the quietest 0.1 s spot near t, so no word is cut in half"""
    import numpy as np
    a = max(0.0, float(t) - win)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(2 * win), "-i", v, "-ac", "1", "-ar", "8000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    n = 800
    rms = [float(np.sqrt(np.mean(x[i:i + n] ** 2))) for i in range(0, len(x) - n, n)]
    if not rms:
        return float(t)
    i = int(np.argmin(rms))
    print("snap", t, "->", round(a + i * 0.1 + 0.05, 2), "rms", [round(r) for r in rms])
    return a + i * 0.1 + 0.05


def make(v, start, end, hook, out):
    start = str(round(snap(v, start), 2))
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", v], capture_output=True, text=True)
    w, h = map(int, r.stdout.strip().split(","))
    hook_png(hook, w, h, "/tmp/hook.png")
    dur = float(end) - float(start)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", start, "-i", v, "-i", "/tmp/hook.png", "-t", str(dur),
                    "-filter_complex", "[0:v][1:v]overlay=0:0:enable='lt(t,3)'[v];[0:a]afade=t=out:st=%.2f:d=0.6[a]" % (dur - 0.6),
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "5M", "-bufsize", "10M", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", out], check=True)
    print("made", out, dur, "s")


if __name__ == "__main__":
    if sys.argv[1] == "probe":
        probe(sys.argv[2])
    else:
        make(*sys.argv[2:7])
