"""Sabaq-amoz cartoon kahani (test): code-drawn 2D characters, Charon voice, lip-sync to the voice.
Usage: python kahani/make_kahani.py kahani/diya.json out.mp4 [--fake]   (--fake = no TTS, dummy timing)"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

W, H = 1620, 2880          # world canvas
OW, OH = 1080, 1920        # output
FPS = 30
SR = 24000
OUT = (55, 28, 18)         # outline colour
CLAY = (196, 102, 52)
MOON = (250, 243, 212)
rnd = random.Random(7)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------- background (drawn once, 2x, downsampled) ----------------
def make_bg():
    s = 2
    g = np.zeros((H * s, W * s, 3), np.float32)
    top, mid, low = np.array([10, 14, 46]), np.array([46, 30, 96]), np.array([120, 62, 112])
    y = np.linspace(0, 1, H * s)[:, None]
    a = np.clip(y / 0.55, 0, 1)
    b = np.clip((y - 0.55) / 0.2, 0, 1)
    col = top * (1 - a) + mid * a
    col = col * (1 - b) + low * b
    g[:] = col[:, None, :] if col.ndim == 2 else col
    im = Image.fromarray(g.astype(np.uint8))
    d = ImageDraw.Draw(im)
    # far hills
    pts = [(0, H * s)]
    for x in range(0, W * s + 40, 40):
        pts.append((x, int((1880 + 60 * math.sin(x / 520) + 30 * math.sin(x / 170)) * s / 1)))
    pts.append((W * s, H * s))
    d.polygon(pts, fill=(40, 26, 70))
    # village houses
    x = 60
    while x < W - 100:
        w = rnd.randint(110, 190)
        h = rnd.randint(110, 200)
        base = 1960 + rnd.randint(-15, 15)
        X, B, Wd, Hh = x * s, base * s, w * s, h * s
        d.rectangle([X, B - Hh, X + Wd, B + 300 * s], fill=(26, 18, 50))
        if rnd.random() < 0.6:
            d.polygon([(X - 12 * s, B - Hh), (X + Wd // 2, B - Hh - 70 * s), (X + Wd + 12 * s, B - Hh)], fill=(26, 18, 50))
        else:
            d.ellipse([X + Wd // 4, B - Hh - 50 * s, X + 3 * Wd // 4, B - Hh + 40 * s], fill=(26, 18, 50))
        if rnd.random() < 0.7:
            wx = X + rnd.randint(20, w - 50) * s
            wy = B - rnd.randint(40, h - 30) * s
            d.rectangle([wx, wy, wx + 26 * s, wy + 34 * s], fill=(255, 196, 90))
        x += w + rnd.randint(10, 60)
    d.rectangle([0, 2000 * s, W * s, H * s], fill=(24, 16, 44))
    # window frame + sill (foreground)
    wood, light, dark = (104, 64, 40), (146, 96, 60), (70, 42, 26)
    d.rectangle([0, 0, 95 * s, H * s], fill=wood)
    d.rectangle([W * s - 95 * s, 0, W * s, H * s], fill=wood)
    d.rectangle([80 * s, 0, 95 * s, H * s], fill=dark)
    d.rectangle([W * s - 95 * s, 0, W * s - 80 * s, H * s], fill=dark)
    d.rectangle([0, 2250 * s, W * s, H * s], fill=wood)
    d.rectangle([0, 2250 * s, W * s, 2272 * s], fill=light)
    d.rectangle([0, 2272 * s, W * s, 2290 * s], fill=dark)
    for i in range(14):
        yy = rnd.randint(2310, 2860) * s
        x0 = rnd.randint(0, W) * s
        d.line([x0, yy, x0 + rnd.randint(300, 900) * s, yy + rnd.randint(-8, 8) * s], fill=dark, width=3 * s)
    return im.resize((W, H), Image.LANCZOS).convert("RGBA")


def radial(size, color, power=2.0):
    y, x = np.mgrid[-1:1:size * 1j, -1:1:size * 1j]
    r = np.clip(1 - np.sqrt(x * x + y * y), 0, 1) ** power
    a = np.zeros((size, size, 4), np.uint8)
    a[..., 0], a[..., 1], a[..., 2] = color
    a[..., 3] = (r * 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


# ---------------- faces ----------------
def brow(d, x1, y1, x2, y2, w):
    d.line([x1, y1, x2, y2], fill=OUT, width=int(w))
    for (x, y) in ((x1, y1), (x2, y2)):
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=OUT)


def face(d, cx, cy, s, mood, blink, mouth, look, skin, iris=(60, 110, 40)):
    ex, ew, eh = 0.42 * s, 0.30 * s, 0.38 * s
    if mood == "scared":
        ew, eh = ew * 1.15, eh * 1.2
    lw = max(2, int(0.06 * s))
    if mood in ("happy", "kind"):
        for side in (-1, 1):
            x = cx + side * ex * 1.25
            d.ellipse([x - 0.22 * s, cy + 0.38 * s, x + 0.22 * s, cy + 0.58 * s], fill=(255, 120, 120, 90))
    for side in (-1, 1):
        x, y = cx + side * ex, cy
        d.ellipse([x - ew, y - eh, x + ew, y + eh], fill=(255, 255, 255), outline=OUT, width=lw)
        pr = ew * (0.42 if mood == "scared" else 0.58)
        px, py = x + look[0] * ew * 0.38, y + look[1] * eh * 0.32
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=iris)
        q = pr * 0.55
        d.ellipse([px - q, py - q, px + q, py + q], fill=(20, 16, 12))
        h = pr * 0.28
        d.ellipse([px + pr * 0.15, py - pr * 0.55, px + pr * 0.15 + 2 * h, py - pr * 0.55 + 2 * h], fill=(255, 255, 255))
        lid = blink
        if mood == "proud":
            lid = max(lid, 0.42)
        elif mood == "sad":
            lid = max(lid, 0.32)
        if lid > 0.01:
            v = max(-1.0, min(1.0, 2 * lid - 1))
            a = math.degrees(math.asin(v))
            d.chord([x - ew, y - eh, x + ew, y + eh], 180 - a, 360 + a, fill=skin, outline=OUT, width=lw)
        # eyebrows
        by = y - eh - 0.16 * s
        inner, outer = x - side * ew * 0.9, x + side * ew * 0.95
        if mood == "proud":
            dy_in, dy_out = (0.05 * s, -0.08 * s) if side < 0 else (-0.10 * s, -0.10 * s)
        elif mood == "scared":
            dy_in, dy_out = -0.16 * s, 0.02 * s
            by -= 0.08 * s
        elif mood == "sad":
            dy_in, dy_out = -0.10 * s, 0.06 * s
        else:
            dy_in, dy_out = 0.0, -0.04 * s
        brow(d, inner, by + dy_in, outer, by + dy_out, 0.10 * s)
    my = cy + 0.66 * s
    if mouth > 0.08:
        mw = 0.30 * s * (0.85 + 0.35 * mouth)
        mh = 0.05 * s + 0.30 * s * mouth
        if mood == "scared":
            mw *= 0.75
        d.ellipse([cx - mw, my - mh, cx + mw, my + mh], fill=(110, 24, 36), outline=OUT, width=lw)
        if mh > 0.12 * s:
            d.chord([cx - mw * 0.6, my + mh * 0.1, cx + mw * 0.6, my + mh * 0.95], 0, 180, fill=(232, 110, 120))
    elif mood == "scared":
        d.ellipse([cx - 0.10 * s, my - 0.10 * s, cx + 0.10 * s, my + 0.12 * s], fill=(110, 24, 36), outline=OUT, width=lw)
    elif mood == "sad":
        d.arc([cx - 0.26 * s, my, cx + 0.26 * s, my + 0.34 * s], 205, 335, fill=OUT, width=int(lw * 1.4))
    elif mood == "proud":
        d.arc([cx - 0.30 * s, my - 0.30 * s, cx + 0.34 * s, my + 0.10 * s], 15, 120, fill=OUT, width=int(lw * 1.4))
    else:
        big = mood in ("happy", "kind", "smile")
        r = 0.32 * s if big else 0.24 * s
        d.arc([cx - r, my - r * 0.9, cx + r, my + r * 0.4], 25, 155, fill=OUT, width=int(lw * 1.4))


# ---------------- characters ----------------
def diya_body():
    s = 2
    im = Image.new("RGBA", (800 * s, 560 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    S = lambda *v: [p * s for p in v]
    d.polygon(S(560, 205, 735, 168, 748, 190, 600, 268), fill=CLAY, outline=OUT, width=6 * s)
    d.ellipse(S(255, 420, 465, 478), fill=(150, 72, 38), outline=OUT, width=6 * s)
    d.chord(S(80, 20, 640, 440), 0, 180, fill=CLAY, outline=OUT, width=6 * s)
    d.chord(S(150, 60, 640, 440), 20, 120, fill=(170, 84, 42))
    d.ellipse(S(80, 188, 640, 272), fill=(176, 88, 44), outline=OUT, width=6 * s)
    d.ellipse(S(112, 202, 608, 258), fill=(96, 58, 18))
    d.ellipse(S(200, 212, 420, 236), fill=(150, 104, 40))
    for i in range(13):
        a = math.radians(160 - i * 11.5)
        x, y = 360 + 255 * math.cos(a), 232 + 150 * math.sin(a) * 0.55 + 70
        d.ellipse(S(x - 8, y - 8, x + 8, y + 8), fill=(250, 214, 120))
    d.arc(S(110, 60, 400, 420), 110, 160, fill=(232, 150, 90), width=8 * s)
    return im.resize((800, 560), Image.LANCZOS)


def moon_body():
    s = 2
    R = 250
    im = Image.new("RGBA", (2 * R * s, 2 * R * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, 2 * R * s - 1, 2 * R * s - 1], fill=MOON, outline=(214, 198, 150), width=8 * s)
    for (x, y, r) in ((140, 120, 38), (370, 160, 26), (330, 400, 44), (110, 330, 22), (250, 70, 18)):
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=(234, 224, 186))
    return im.resize((2 * R, 2 * R), Image.LANCZOS)


def flame(d, fx, fy, size, sway, t):
    for scale, col, lift in ((1.0, (255, 122, 24), 0), (0.68, (255, 196, 46), 0.06), (0.38, (255, 248, 214), 0.12)):
        h = 150 * size * scale * (1 + 0.06 * math.sin(t * 23) + 0.04 * math.sin(t * 37))
        r = 42 * size * scale
        pts = []
        for i in range(48):
            u = 2 * math.pi * i / 48
            px = math.sin(u) * math.sin(u / 2) ** 1.4
            py = math.cos(u)
            k = (py + 1) / 2
            x = fx + px * r * 1.15 + sway * k * k * h * 0.9
            y = fy - h * lift - (py + 1) / 2 * h + (1 - k) * r * 0.2
            pts.append((x, y))
        d.polygon(pts, fill=col)


# ---------------- audio ----------------
def pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def build_audio(story, workdir, fake):
    segs, chunks, t = [], [], 0.45
    chunks.append(np.zeros(int(SR * 0.45), np.float32))
    for i, sg in enumerate(story["segments"]):
        if fake:
            n = int(SR * (0.45 * len(sg["text"].split()) + 0.4))
            tt = np.arange(n) / SR
            a = (0.3 * np.abs(np.sin(tt * 9)) * (np.sin(tt * 1.7) > -0.6)).astype(np.float32) * np.sin(tt * 900)
        else:
            from gemini_tts import speak
            p = os.path.join(workdir, f"seg{i}.mp3")
            if not speak(sg["text"], p, voice="Charon", style=sg["style"] + "\n\n"):
                raise SystemExit("TTS failed")
            a = pcm(p)
            nz = np.where(np.abs(a) > 0.01)[0]
            if len(nz):
                a = a[max(0, nz[0] - 1200): nz[-1] + 2400]
        segs.append((t, t + len(a) / SR))
        chunks.append(a)
        gap = 0.4
        chunks.append(np.zeros(int(SR * gap), np.float32))
        t += len(a) / SR + gap
    chunks.append(np.zeros(int(SR * 1.6), np.float32))
    voice = np.concatenate(chunks)
    total = len(voice) / SR
    # soft wind noise only where the story has wind
    wind = np.zeros_like(voice)
    noise = np.cumsum(np.random.default_rng(1).normal(0, 1, len(voice))).astype(np.float32)
    noise -= np.convolve(noise, np.ones(4000) / 4000, mode="same")
    noise /= (np.abs(noise).max() + 1e-6)
    env = np.zeros_like(voice)
    for (a, b), sg in zip(segs, story["segments"]):
        if sg["wind"]:
            env[int(a * SR) - SR // 2: int(b * SR) + SR // 3] = 1
    env = np.convolve(env, np.ones(SR // 2) / (SR // 2), mode="same")
    wind = noise * env * 0.22 * (0.7 + 0.3 * np.sin(np.arange(len(voice)) / SR * 2.3))
    mix = np.clip(voice + wind, -1, 1)
    wav = os.path.join(workdir, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav],
                   input=mix.astype(np.float32).tobytes(), check=True)
    # per-frame loudness of the voice (for lip-sync)
    hop = SR // FPS
    nf = int(total * FPS)
    rms = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(nf)])
    ref = np.percentile(rms[rms > 0.005], 90) if (rms > 0.005).any() else 1
    amp = np.clip(rms / ref, 0, 1)
    amp = np.where(amp < 0.12, 0, amp)
    return segs, total, amp, wav


# ---------------- render ----------------
SHOTS = {"wide": (870, 1520, 1.3), "diya": (960, 1990, 1.85), "moon": (620, 1060, 1.75)}


def main():
    story = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    fake = "--fake" in sys.argv
    work = os.path.join(os.path.dirname(os.path.abspath(out)), "kahani_work")
    os.makedirs(work, exist_ok=True)
    segs, total, amp, wav = build_audio(story, work, fake)
    S = story["segments"]
    bg = make_bg()
    dbody, mbody = diya_body(), moon_body()
    glow = radial(700, (255, 170, 70), 2.2)
    mglow = radial(900, (210, 210, 255), 2.5)
    stars = [(rnd.randint(110, W - 110), rnd.randint(30, 1750), rnd.uniform(1.5, 4.5), rnd.uniform(0, 6.3)) for _ in range(170)]
    leaves = [(rnd.uniform(0, 1), rnd.uniform(1300, 2500), rnd.uniform(0.6, 1.4), rnd.choice([(120, 170, 60), (210, 140, 50)])) for _ in range(14)]
    blinks = []
    t = 1.2
    while t < total:
        blinks.append(t)
        t += rnd.uniform(2.2, 4.0)
    mblinks = [b + 0.9 for b in blinks]

    def blink_at(tt, bl):
        for b in bl:
            if 0 <= tt - b < 0.16:
                return 1 - abs((tt - b) / 0.08 - 1)
        return 0

    nf = len(amp)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    fl, wi = S[0]["flame"], 0.0
    mouth_d = mouth_m = 0.0
    for f in range(nf):
        tt = f / FPS
        k = 0
        for i, (a, b) in enumerate(segs):
            if tt >= a - 0.2:
                k = i
        sg = S[k]
        a, b = segs[k]
        speaking = a <= tt <= b
        fl += (sg["flame"] - fl) * 0.06
        wi += (sg["wind"] - wi) * 0.05
        world = bg.copy()
        dr = ImageDraw.Draw(world, "RGBA")
        for (x, y, r, ph) in stars:
            al = int(120 + 120 * math.sin(tt * 2.1 + ph))
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, al))
        # moon
        mx, my = 540, 1020 + 10 * math.sin(tt * 0.8)
        world.alpha_composite(mglow, (int(mx - 450), int(my - 450)))
        world_rgba = world
        world_rgba.alpha_composite(mbody, (int(mx - 250), int(my - 250)))
        m_target = amp[f] if (speaking and sg["who"] == "moon") else 0
        mouth_m += (m_target - mouth_m) * 0.6
        face(dr, mx, my + 20, 150, sg["moon"], blink_at(tt, mblinks), mouth_m, (0.55, 0.6), MOON, iris=(70, 90, 140))
        # diya
        jit = math.sin(tt * 47) * 7 * wi
        d_target = amp[f] if (speaking and sg["who"] == "diya") else 0
        mouth_d += (d_target - mouth_d) * 0.6
        bob = 5 * math.sin(tt * 2.2) - 10 * mouth_d
        dx, dy = 560 + jit, 1700 + bob
        fx, fy = dx + 742, dy + 184
        gs = int(700 * (0.45 + 0.55 * fl))
        g = glow.resize((gs, gs))
        world.alpha_composite(g, (int(fx - gs / 2), int(fy - 90 * fl - gs / 2)))
        world.alpha_composite(dbody, (int(dx), int(dy)))
        look = (-0.75, -0.7) if sg["who"] in ("diya", "moon") or sg["moon"] == "smile" else (0.1, 0.0)
        face(dr, dx + 360, dy + 318, 118, sg["diya"], blink_at(tt, blinks), mouth_d, look, CLAY)
        flame(dr, fx, fy, fl, wi * 0.9 + 0.05 * math.sin(tt * 3), tt)
        if wi > 0.02:
            for j in range(9):
                ph = (tt * 0.9 + j * 0.37) % 1.0
                yy = 900 + j * 160 + 40 * math.sin(j * 3.1)
                x0 = -300 + ph * (W + 600)
                pts = [(x0 + q * 22, yy + 30 * math.sin((x0 + q * 22) / 160 + j)) for q in range(16)]
                dr.line(pts, fill=(255, 255, 255, int(110 * wi * math.sin(ph * math.pi))), width=6)
            for (p0, ly, sp, col) in leaves:
                ph = (tt * 0.45 * sp + p0) % 1.0
                lx = -100 + ph * (W + 200)
                yy = ly + 80 * math.sin(tt * 3 * sp + p0 * 9)
                rr = 18
                dr.ellipse([lx - rr, yy - rr / 2, lx + rr, yy + rr / 2], fill=col + (int(255 * wi),))
        # camera: cut per segment, slow push-in
        cx, cy, z = SHOTS[sg["shot"]]
        prog = (tt - a) / max(0.5, (segs[k + 1][0] if k + 1 < len(segs) else total) - a)
        z = z * (1 + 0.05 * ease(prog))
        cw, ch = W / z, H / z
        x0 = min(max(cx - cw / 2, 0), W - cw)
        y0 = min(max(cy - ch / 2, 0), H - ch)
        frame = world.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).convert("RGB").resize((OW, OH), Image.BILINEAR)
        arr = np.asarray(frame)
        dark = 1 - 0.28 * wi * (1 - fl) - 0.0
        fade = min(1.0, tt / 0.4, (total - tt) / 1.0)
        mul = max(0.0, dark * fade)
        if mul < 0.999:
            arr = (arr.astype(np.uint16) * int(mul * 256) >> 8).astype(np.uint8)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close()
    ff.wait()
    print("done", out, round(total, 1), "s")


if __name__ == "__main__":
    main()
