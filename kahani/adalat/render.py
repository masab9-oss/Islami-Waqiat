"""Render a 'Janwaron ki Adalat' video from saved pictures + voice lines (no AI calls).
    python kahani/adalat/render.py kahani/adalat/machhar.json out.mp4 [--stills 1.0,5.5,...]"""
import json, math, os, re, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
W, H, FPS, SR = 1080, 1920, 30, 24000
FONT = os.path.join(ROOT, "long", "assets", "fonts", "NotoNastaliqUrdu-Bold.ttf")
rng = np.random.default_rng(4)


# ---------------- sound effects (self-made, no copyright) ----------------
def bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def nz(x):
    return x / (np.abs(x).max() + 1e-9)


def tt(d):
    return np.arange(int(SR * d)) / SR


def noise(t):
    return rng.normal(0, 1, len(t))


def buzz():
    t = tt(1.5)
    f = 560 + 60 * np.sin(2 * np.pi * 1.3 * t) + 12 * np.sin(2 * np.pi * 9 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return nz(sum(np.sin(k * ph) / k for k in range(1, 7)) * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** 0.7)


def slap():
    t = tt(0.25)
    return nz(bp(noise(t), 500, 7000) * np.exp(-t * 45) + 0.6 * np.sin(2 * np.pi * 170 * t) * np.exp(-t * 35))


def knock():
    t = tt(0.35)
    return nz(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * a for f, k, a in ((185, 22, 1), (410, 35, .6), (980, 60, .4)))
              + 0.5 * bp(noise(t), 300, 5000) * np.exp(-t * 90))


def gavel():
    k = knock()
    out = np.zeros(int(SR * 1.0))
    for s in (0, 0.27, 0.54):
        i = int(s * SR)
        out[i:i + len(k)] += k[:len(out) - i]
    return nz(out)


def ding():
    t = tt(0.9)
    return nz(sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1320, 1), (2640, .4), (3960, .2))) * np.exp(-t * 6))


def boom():
    t = tt(1.4)
    return nz(np.sin(2 * np.pi * 52 * t) * np.exp(-t * 2.6) + 0.4 * bp(noise(t), 30, 300) * np.exp(-t * 5))


def gasp():
    t = tt(0.9)                                    # many voices breathing in: noise shaped by moving vowel bands
    x = sum(bp(noise(t), f * 0.85, f * 1.15) * a for f, a in ((600, 1), (900, .9), (1300, .8), (2500, .6)))
    v = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.35 * t / t[-1])) / SR) for f in (260, 330, 390, 470))
    return nz(nz(x) + 0.35 * nz(v)) * (np.minimum(1, t / 0.45) ** 2) * np.exp(-np.maximum(0, t - 0.5) * 9)


def page():
    t = tt(0.5)
    return nz(bp(noise(t), 1500, 8000) * (np.sin(np.pi * t / t[-1]) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * t)))


def applause():
    out = np.zeros(int(SR * 6))
    t = tt(0.05)
    for _ in range(620):
        c = bp(noise(t), 700, 5500) * np.exp(-t * 110) * rng.uniform(.3, 1)
        i = int(rng.uniform(0, len(out) - len(c)))
        out[i:i + len(c)] += c
    e = np.arange(len(out)) / SR
    return nz(out) * np.minimum(1, e / 0.5)


def whoosh():
    t = tt(0.5)
    return nz(bp(noise(t), 400, 3500) * np.exp(-((t - 0.25) / 0.1) ** 2))


FX = {k: globals()[k] for k in ("buzz", "slap", "gavel", "ding", "boom", "gasp", "page", "applause", "whoosh")}


def voice(path, pitch, speed=1.0):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af",
                        f"aresample={SR},asetrate={int(SR * pitch)},aresample={SR},atempo={speed / pitch:.4f}",
                        "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(r, np.float32).copy()
    on = np.abs(v) > 0.05
    return v * (0.13 / (np.sqrt(np.mean(v[on] ** 2)) + 1e-9)) if on.any() else v


# ---------------- text ----------------
def text(s, size, fill, stroke=6, maxw=W - 80):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while True:
        f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        b = d.textbbox((0, 0), s, font=f, direction="rtl", stroke_width=stroke)
        if b[2] - b[0] <= maxw:
            break
        size -= 3
    im = Image.new("RGBA", (b[2] - b[0] + 20, b[3] - b[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), s, font=f, fill=fill, direction="rtl", stroke_width=stroke, stroke_fill=(18, 12, 8, 255))
    return im


def plate(rows, bg, edge, pad=36, gap=6):
    w = max(r.width for r in rows) + pad * 2
    h = sum(r.height for r in rows) + gap * (len(rows) - 1) + pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([3, 3, w - 4, h - 4], 30, fill=bg, outline=edge, width=6)
    y = pad // 2
    for r in rows:
        im.alpha_composite(r, ((w - r.width) // 2, y))
        y += r.height + gap
    return im


def main():
    st = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    d = os.path.splitext(sys.argv[1])[0]
    L = st["lines"]
    vs = [voice(os.path.join(d, f"v{i:02d}.mp3"), st["voices"][l["who"]]["pitch"], st["voices"][l["who"]].get("speed", 1.0)) for i, l in enumerate(L)]
    want = st.get("max_seconds", 52)
    speech = sum(len(v) for v in vs) / SR
    # timeline
    t, seg = 0.45, []
    for l, v in zip(L, vs):
        t += l.get("pre", 0.0)
        seg.append((t, t + len(v) / SR))
        t = seg[-1][1] + l.get("gap", 0.2)
    total = t + 1.1
    print(f"speech {speech:.1f}s total {total:.1f}s (target <= {want})")
    n = int(total * SR)
    vo, fx = np.zeros(n), np.zeros(n)

    def put(x, at, vol):
        i = max(0, int(at * SR))
        x = x[:n - i]
        fx[i:i + len(x)] += x * vol
    for (a, b), v, l in zip(seg, vs, L):
        i = int(a * SR)
        vo[i:i + len(v)] += v[:n - i]
        for s in l["sfx"]:
            put(FX[s[0]](), (b if len(s) > 3 else a) + s[1], s[2] * 0.5)
    # pictures
    vt = []
    for k, l in enumerate(L):
        a = 0.0 if k == 0 else seg[k][0] - 0.14
        b = total if k == len(L) - 1 else seg[k + 1][0] - 0.14
        cut = l.get("cut", 0.5)
        ps = l["pics"]
        for j, p in enumerate(ps):
            e = [0, 1] if len(ps) == 1 else [0, cut, 1]
            vt.append((a + (b - a) * e[j], a + (b - a) * e[j + 1], p, k))
            if vt[-1][0] > 0:
                put(whoosh(), vt[-1][0] - 0.25, 0.1)
    t_ = np.arange(n) / SR                         # very soft playful plucked bass so silence never feels dead
    bed = np.zeros(n)
    notes = [98, 0, 147, 0, 117, 0, 147, 139]
    for q in range(int(total / 0.3)):
        f = notes[q % 8]
        if f:
            i = int(q * 0.3 * SR)
            u = tt(0.28)
            x = (np.sin(2 * np.pi * f * u) + .4 * np.sin(4 * np.pi * f * u)) * np.exp(-u * 13)
            bed[i:i + len(x)] += x[:n - i]
    talk = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(SR // 5) / (SR // 5), "same")
    mix = vo * 1.25 + fx * (1 - 0.35 * np.clip(talk * 3, 0, 1)) + bed * st.get("bed", 0)   # off: Facebook videos must have no music
    mix = np.tanh(mix * 1.1) * 0.95
    wav = out + ".wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                    "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", wav], input=mix.astype(np.float32).tobytes(), check=True)
    # loudness per frame -> the picture "talks" (small squash bounce)
    lo = np.array([np.sqrt(np.mean(vo[int(f / FPS * SR):int((f + 1) / FPS * SR) + 1] ** 2)) if f / FPS < total else 0
                   for f in range(int(total * FPS))])
    lo = np.convolve(np.clip(lo / 0.16, 0, 1), [0.25, 0.5, 0.25], "same")

    BW, BH = int(W * 1.3), int(H * 1.3)
    big = {}
    for p in {v[2] for v in vt}:
        im = Image.open(os.path.join(d, p + ".jpg")).convert("RGB").resize((BW, BH), Image.LANCZOS)
        big[p] = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.06)).enhance(1.1)

    # overlays, drawn once
    head = plate([text("شیر کی عدالت", 50, "#FFE08A", 3)], (60, 32, 14, 225), (212, 160, 60, 255), pad=30)
    caps = []
    for l, (a, b) in zip(L, seg):
        vo_ = st["voices"][l["who"]]
        parts = [x.strip() for x in re.split(r"(?<=[،۔!؟])\s*", l["text"]) if x.strip()]
        merged = []
        for x in parts:                                # join tiny pieces
            if merged and (len(merged[-1]) < 9 or len(x) < 9) and len(merged[-1]) + len(x) < 34:
                merged[-1] += " " + x
            else:
                merged.append(x)
        tag = plate([text(vo_["label"], 40, "#1a120a", 0)], vo_["color"], (25, 16, 8, 255), pad=24)
        s = a
        for x in merged:
            e = s + (b - a) * len(x) / sum(map(len, merged))
            c = text(x, 74, vo_["color"], 7)
            box = Image.new("RGBA", (W, tag.height + c.height + 4), (0, 0, 0, 0))
            box.alpha_composite(tag, ((W - tag.width) // 2, 0))
            box.alpha_composite(c, ((W - c.width) // 2, tag.height + 4))
            caps.append((s, e + (0.2 if x is merged[-1] else 0), box))
            s = e
    extra = []                                         # (start, end, sprite, _): shown in place of the title plate
    for l, (a, b), nx in zip(L, seg, seg[1:] + [(total, total)]):
        if l.get("stamp"):
            extra.append((a + 0.35 * (b - a), b + 0.25, plate([text(st.get("case_label") or f"مقدمہ نمبر {st.get('case_no', 1)}", 58, "#FFFFFF", 3), text(st["case"], 82, "#FFD34D", 5)],
                                                 (120, 20, 16, 235), (255, 211, 77, 255)), 0))
        if l.get("no_title"):                          # nothing over the top of this picture
            extra.append((a - 0.14, nx[0] - 0.14, Image.new("RGBA", (2, 2), (0, 0, 0, 0)), 0))
        if l.get("fact"):
            extra.append((a + 0.2, b + 0.1, plate([text("بالکل سچا فیکٹ", 56, "#FFFFFF", 3)], (18, 110, 60, 235), (255, 255, 255, 255)), 0))
    vl = [(a, b) for l, (a, b) in zip(L, seg) if l.get("vote")]
    if vl:
        ops = [plate([text(x, 54, "#1a120a", 0)], c, (25, 16, 8, 255), pad=26)
               for x, c in zip(st.get("options", ["1 انسان", "2 مچھر", "3 بیگم"]), ("#7FD6FF", "#9BE86B", "#FF9EC7"))]
        row = Image.new("RGBA", (sum(o.width for o in ops) + 20 * (len(ops) - 1), max(o.height for o in ops)), (0, 0, 0, 0))
        x = row.width
        for o in ops:                                  # right to left
            x -= o.width
            row.alpha_composite(o, (x, (row.height - o.height) // 2))
            x -= 20
        card = plate([text("مجرم کون؟", 74, "#FFD34D", 5), row], (30, 22, 60, 235), (255, 211, 77, 255), gap=4)
        extra.append((vl[0][0] + (vl[0][1] - vl[0][0]) * 0.42, total, card, 0))

    def frame(f):
        t = f / FPS
        i = max(j for j, v in enumerate(vt) if t >= v[0] or j == 0)
        a, b, p, k = vt[i]
        u = min(1, max(0, (t - a) / (b - a)))
        z = 1.03 + (0.13 * u if i % 2 == 0 else 0.13 * (1 - u)) + 0.10 * math.exp(-(t - a) * 9)   # drift + snap on the cut
        amp = lo[min(f, len(lo) - 1)]
        z += 0.018 * amp
        sh = max([math.exp(-(t - (sa + s[1])) * 7) for (sa, _), l in zip(seg, L) for s in l["sfx"]
                  if s[0] in ("gavel", "slap", "boom") and t >= sa + s[1]] or [0])
        cw, ch = BW / z / 1.0, BH / z
        x0 = (BW - cw) / 2 + 26 * sh * math.sin(t * 71) + 5 * math.sin(t * 1.6 + i)
        y0 = (BH - ch) / 2 + 22 * sh * math.cos(t * 83) - 10 * amp
        x0, y0 = min(max(x0, 0), BW - cw), min(max(y0, 0), BH - ch)
        im = big[p].resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        if not any(s <= t < e for (s, e, _, _) in extra):     # cards take the title's place, so faces stay visible
            im.paste(head, ((W - head.width) // 2, 120), head)
        for (s, e, spr, _) in extra:
            if s <= t < e:
                q = min(1, (t - s) / 0.16)
                g = 1.5 - 0.5 * q if q < 1 else 1
                sp = spr if g == 1 else spr.resize((int(spr.width * g), int(spr.height * g)))
                im.paste(sp, ((W - sp.width) // 2, 60 + spr.height // 2 - sp.height // 2), sp)
        for (s, e, spr) in caps:
            if s <= t < e:
                im.paste(spr, (0, 1330), spr)
                break
        return im

    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")] if sys.argv[-1] != "--stills" else \
             [(v[0] * 0.35 + v[1] * 0.65) for v in vt]
        s = Image.new("RGB", (5 * 324, math.ceil(len(ts) / 5) * 576))
        for j, x in enumerate(ts):
            s.paste(frame(int(x * FPS)).resize((324, 576)), (j % 5 * 324, j // 5 * 576))
        s.save(out + ".sheet.jpg", quality=88)
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "6000k", "-bufsize", "12000k",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        ff.stdin.write(frame(f).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    print("done", round(dur, 1), "s", os.path.getsize(out) // 1024, "KB")
    if not st.get("min_seconds", 35) <= dur <= 62 or os.path.getsize(out) > 48e6:
        raise SystemExit("length or size is wrong")


if __name__ == "__main__":
    main()
