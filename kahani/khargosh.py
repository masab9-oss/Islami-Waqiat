"""Test: Khargosh aur Kachhua (side-scrolling jungle, code-drawn animals, lip-sync, sound effects).
Usage: python kahani/khargosh.py kahani/khargosh.json out.mp4 [--fake]"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_kahani import FPS, OH, OUT, OW, H, W, build_audio, ease, face  # noqa: E402

G = 2300            # ground line where feet stand
SW = 3240           # tile width of scrolling layers
FUR, FUR2, PINK = (246, 242, 236), (226, 218, 210), (246, 170, 180)
SKIN, SHELL, PLATE = (142, 192, 92), (160, 118, 58), (128, 90, 40)
rnd = random.Random(11)


def oval(d, cx, cy, rx, ry, ang=0.0, fill=None, outline=OUT, width=6):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(40):
        u = 2 * math.pi * i / 40
        x, y = rx * math.cos(u), ry * math.sin(u)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    d.polygon(pts, fill=fill, outline=outline, width=width)


def wrap_draw(fn, x, *a):
    for dx in (0, SW, -SW):
        fn(x + dx, *a)


# ---------------- scenery (once) ----------------
def make_layers():
    sky = np.zeros((H, W, 3), np.float32)
    y = np.linspace(0, 1, H)[:, None]
    t = np.clip(y / 0.62, 0, 1)
    sky[:] = (np.array([96, 176, 236]) * (1 - t) + np.array([206, 236, 252]) * t)[:, None, :]
    sky = Image.fromarray(sky.astype(np.uint8))
    d = ImageDraw.Draw(sky, "RGBA")
    for r, a in ((260, 40), (200, 60), (150, 90)):
        d.ellipse([1300 - r, 380 - r, 1300 + r, 380 + r], fill=(255, 246, 200, a))
    d.ellipse([1210, 290, 1390, 470], fill=(255, 236, 150))

    clouds = Image.new("RGBA", (SW, 900), (0, 0, 0, 0))
    dc = ImageDraw.Draw(clouds)
    for i in range(6):
        cx, cy = i * SW / 6 + rnd.randint(0, 300), rnd.randint(150, 700)

        def cl(x, cy=cy):
            for (ox, oy, r) in ((0, 0, 90), (90, 20, 70), (-90, 25, 65), (40, -45, 70), (-40, -35, 60)):
                dc.ellipse([x + ox - r, cy + oy - r, x + ox + r, cy + oy + r], fill=(255, 255, 255, 235))
        wrap_draw(cl, cx)

    hills = Image.new("RGBA", (SW, 800), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hills)
    for base, amp, k, col in ((300, 110, (2, 5), (156, 206, 124)), (470, 90, (3, 7), (112, 178, 86))):
        pts = [(0, 800)]
        for x in range(0, SW + 1, 30):
            u = 2 * math.pi * x / SW
            pts.append((x, base + amp * math.sin(k[0] * u + base) + amp * 0.4 * math.sin(k[1] * u)))
        pts.append((SW, 800))
        dh.polygon(pts, fill=col)

    trees = Image.new("RGBA", (SW, 700), (0, 0, 0, 0))
    dt = ImageDraw.Draw(trees)
    for i in range(11):
        tx = i * SW / 11 + rnd.randint(-60, 60)
        sc = rnd.uniform(0.7, 1.1)

        def tr(x, sc=sc):
            dt.rectangle([x - 22 * sc, 420, x + 22 * sc, 700], fill=(120, 82, 50))
            for (ox, oy, r, c) in ((0, 330, 150, (64, 140, 62)), (-100, 400, 110, (58, 128, 56)),
                                   (100, 400, 110, (58, 128, 56)), (0, 250, 110, (78, 156, 70))):
                dt.ellipse([x + (ox - r) * sc, oy * 1.0 - r * sc + (1 - sc) * 200, x + (ox + r) * sc,
                            oy + r * sc + (1 - sc) * 200], fill=c)
        wrap_draw(tr, tx)

    ground = Image.new("RGB", (SW, H - 1950), (104, 176, 64))
    dg = ImageDraw.Draw(ground)
    top, bot = 190, 470
    dg.rectangle([0, top, SW, bot], fill=(214, 176, 112))
    dg.rectangle([0, top, SW, top + 14], fill=(170, 138, 84))
    dg.rectangle([0, bot - 10, SW, bot], fill=(170, 138, 84))
    dg.rectangle([0, bot, SW, H - 1950], fill=(92, 162, 58))
    for _ in range(160):
        x, yy = rnd.randint(0, SW), rnd.randint(top + 20, bot - 20)
        r = rnd.randint(4, 11)
        dg.ellipse([x - r, yy - r * 0.6, x + r, yy + r * 0.6], fill=(186, 150, 96))
    for _ in range(900):
        x, yy = rnd.randint(0, SW), rnd.choice([rnd.randint(0, top), rnd.randint(bot, H - 1950)])
        h = rnd.randint(14, 40)
        dg.line([x, yy, x + rnd.randint(-8, 8), yy - h], fill=(70, 138, 44), width=4)
    for _ in range(70):
        x, yy = rnd.randint(0, SW), rnd.choice([rnd.randint(20, top - 20), rnd.randint(bot + 30, H - 1990)])
        c = rnd.choice([(255, 255, 255), (255, 220, 70), (250, 140, 180)])
        for (ox, oy) in ((-8, 0), (8, 0), (0, -8), (0, 8)):
            dg.ellipse([x + ox - 7, yy + oy - 7, x + ox + 7, yy + oy + 7], fill=c)
        dg.ellipse([x - 5, yy - 5, x + 5, yy + 5], fill=(240, 170, 40))
    two = lambda im: (lambda c: (c.paste(im, (0, 0)), c.paste(im, (SW, 0)), c)[2])(Image.new(im.mode, (SW * 2, im.height)))
    return sky, two(clouds), two(hills), two(trees), two(ground)


def strip(im, off):
    o = int(off) % SW
    return im.crop((o, 0, o + W, im.height))


# ---------------- props ----------------
def big_tree(d, x):
    d.polygon([(x - 70, G - 60), (x - 45, G - 760), (x + 45, G - 760), (x + 80, G - 60)], fill=(124, 84, 50), outline=OUT, width=6)
    d.ellipse([x - 260, G - 90, x + 280, G - 10], fill=(70, 130, 50, 120))
    for (ox, oy, r, c) in ((0, -900, 300, (60, 136, 58)), (-230, -760, 210, (54, 124, 52)), (240, -760, 210, (54, 124, 52)),
                           (-110, -1080, 200, (76, 156, 68)), (130, -1060, 200, (76, 156, 68))):
        d.ellipse([x + ox - r, G + oy - r, x + ox + r, G + oy + r], fill=c)


def finish(d, x1, x2):
    for x in (x1, x2):
        d.rectangle([x - 14, G - 700, x + 14, G + 40], fill=(120, 120, 130), outline=OUT, width=5)
    sq = 40
    for i in range(int((x2 - x1) / sq)):
        for j in range(3):
            c = (30, 30, 30) if (i + j) % 2 else (250, 250, 250)
            d.rectangle([x1 + 14 + i * sq, G - 700 + j * sq, x1 + 14 + (i + 1) * sq, G - 700 + (j + 1) * sq], fill=c)
    mid = (x1 + x2) / 2
    d.polygon([(mid - 18, G - 110), (mid + 18, G - 110), (mid + 40, G + 120), (mid - 4, G + 120)], fill=(250, 250, 250))


def start_line(d, x):
    d.polygon([(x - 16, G - 110), (x + 16, G - 110), (x + 38, G + 120), (x - 6, G + 120)], fill=(250, 250, 250))


# ---------------- animals ----------------
def ear(d, bx, by, a, length=118):
    r = math.radians(a)
    cx, cy = bx + math.sin(r) * length, by - math.cos(r) * length
    oval(d, cx, cy, 38, length + 8, a, fill=FUR)
    oval(d, cx + math.sin(r) * 6, cy - math.cos(r) * 6, 18, length - 30, a, fill=PINK, outline=None)


def rabbit(d, x, pose, mood, blink, mouth, t, ph):
    if pose == "sleep":
        oval(d, x - 168, G - 118, 32, 32, fill=FUR)
        oval(d, x, G - 98, 178, 96, fill=FUR)
        oval(d, x + 30, G - 80, 110, 55, fill=FUR2, outline=None)
        oval(d, x + 120, G - 26, 82, 26, fill=FUR)
        hx, hy = x + 195, G - 128 - 4 * math.sin(t * 1.4)
        ear(d, hx - 30, hy - 55, -78)
        ear(d, hx + 5, hy - 65, -64)
        oval(d, hx, hy, 108, 96, fill=FUR)
        fx, fy, s = hx + 15, hy - 18, 78
        look = (0.3, 0.1)
    else:
        run = pose == "run"
        yo = -abs(math.sin(ph)) * 95 if run else 4 * math.sin(t * 2.6) - 10 * mouth
        fo = math.sin(ph) * 75 if run else 0
        tilt = -14 if run else 0
        ea = -40 if run else 0
        oval(d, x - 112, G - 160 + yo, 34, 34, fill=FUR)
        oval(d, x - 50 - fo, G - 24 + yo * 0.5, 76, 28, fill=FUR2)
        oval(d, x, G - 185 + yo, 118, 150, tilt, fill=FUR)
        oval(d, x + 28, G - 165 + yo, 66, 100, tilt, fill=FUR2, outline=None)
        oval(d, x + 62 + fo, G - 24 + yo * 0.5, 76, 28, fill=FUR)
        oval(d, x + 82, G - 235 + yo, 26, 56, -35 + (fo * 0.4 if run else 0), fill=FUR)
        hx, hy = x + 40 + (20 if run else 0), G - 405 + yo
        ear(d, hx - 40, hy - 70, -14 + ea + 3 * math.sin(t * 3))
        ear(d, hx + 28, hy - 78, 12 + ea + 3 * math.sin(t * 3 + 1))
        oval(d, hx, hy, 112, 102, fill=FUR)
        fx, fy, s = hx + 12, hy - 18, 80
        look = (0.6, 0.1)
    face(d, fx, fy, s, mood, blink, mouth, look, FUR, iris=(120, 76, 44))
    nx, ny = fx, fy + 0.44 * s
    d.ellipse([nx - 13, ny - 9, nx + 13, ny + 9], fill=(232, 120, 140), outline=OUT, width=3)
    for side in (-1, 1):
        for k in (-1, 0, 1):
            d.line([nx + side * 22, ny + 6 + k * 4, nx + side * 92, ny + k * 16], fill=(120, 110, 110), width=3)
    return hx, hy


def tortoise(d, x, mood, blink, mouth, t, ph, moving):
    lo = math.sin(ph) * 26 if moving else 0
    bob = abs(math.sin(ph)) * 7 if moving else 2 * math.sin(t * 1.6)
    for (lx, sgn, col) in ((-140, 1, (120, 168, 78)), (40, -1, (120, 168, 78)), (-90, -1, SKIN), (110, 1, SKIN)):
        oval(d, x + lx + sgn * lo, G - 52, 36, 58, fill=col)
    d.polygon([(x - 190, G - 150), (x - 250, G - 115), (x - 185, G - 115)], fill=SKIN, outline=OUT, width=5)
    hx, hy = x + 255 + (8 * math.sin(ph) if moving else 0), G - 232 - bob - 6 * mouth
    oval(d, (x + 150 + hx) / 2, (G - 160 + hy) / 2, 78, 40, -30, fill=SKIN)
    oval(d, hx, hy, 86, 74, fill=SKIN)
    sy = -bob
    d.chord([x - 205, G - 365 + sy, x + 205, G + 45 + sy], 180, 360, fill=SHELL, outline=OUT, width=6)
    for (px, py, rx, ry) in ((0, -275, 62, 46), (-112, -215, 52, 38), (112, -215, 52, 38), (-58, -318, 42, 28),
                             (58, -318, 42, 28), (-175, -175, 22, 20), (175, -175, 22, 20)):
        oval(d, x + px, G + py + sy, rx, ry, fill=PLATE, outline=(96, 66, 28), width=4)
    d.arc([x - 170, G - 340 + sy, x + 90, G - 60 + sy], 200, 250, fill=(206, 166, 100), width=10)
    oval(d, x, G - 160 + sy, 210, 24, fill=(110, 78, 36))
    face(d, hx + 16, hy - 14, 56, mood, blink, mouth, (-0.6, 0) if mood == "calm" else (0.2, 0), SKIN, iris=(60, 40, 20))
    return hx, hy


def dust(d, x, t, strength):
    for k in range(4):
        ph = (t * 2.2 + k * 0.25) % 1.0
        r = 20 + ph * 50
        d.ellipse([x - 120 - ph * 120 - r, G - 30 - ph * 40 - r, x - 120 - ph * 120 + r, G - 30 - ph * 40 + r],
                  fill=(200, 170, 120, int(150 * (1 - ph) * strength)))


def zzz(d, x, y, t):
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1.0
        s = 18 + ph * 26
        zx, zy = x + 40 + ph * 90, y - 40 - ph * 220
        a = int(255 * math.sin(math.pi * ph))
        d.line([(zx - s, zy - s), (zx + s, zy - s), (zx - s, zy + s), (zx + s, zy + s)], fill=(60, 70, 150, a), width=9)


# ---------------- choreography (per story line) ----------------
TREE, F1, F2, START = 3120, 3780, 4130, 300


def scene(k, p):
    """camera x, shot (cx, cy, zoom) in view coords, rabbit (x, pose, mood), tortoise (x, mood, moving)."""
    wide = (810, 1900, 1.4)
    if k == 0:
        return 0, wide, (520, "stand", "calm"), (960, "smile", False)
    if k == 1:
        return 0, (580, 1950, 1.75), (520, "stand", "proud"), (960, "calm", False)
    if k == 2:
        return 0, (1150, 2080, 1.9), (520, "stand", "proud"), (960, "smile", False)
    if k == 3:
        q = ease(p * 1.3) ** 1.6
        return 140 * p, wide, (520 + 2600 * q, "run", "happy"), (960 + 230 * p, "smile", True)
    if k == 4:
        return 2500, (880, 2020, 1.8), (3250, "sleep", "proud"), (None, "calm", False)
    if k == 5:
        return 2500, wide, (3250, "sleep", "calm"), (2380 + 1250 * p, "smile", True)
    if k == 6:
        return 2880, wide, (3250, "stand" if p > 0.45 else "sleep", "scared"), (3700 + 200 * ease(p * 1.6), "happy", p < 0.6)
    q = ease(p / 0.35)
    return 2880, wide, (3250 + 300 * q, "run" if p < 0.35 else "stand", "sad"), (3900, "happy", False)


def main():
    story = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    work = os.path.join(os.path.dirname(os.path.abspath(out)), "kahani_work")
    os.makedirs(work, exist_ok=True)
    segs, total, amp, wav = build_audio(story, work, "--fake" in sys.argv)
    S = story["segments"]
    sky, clouds, hills, trees, ground = make_layers()
    blinks, t = [], 1.0
    while t < total:
        blinks.append(t)
        t += rnd.uniform(2.2, 4.0)
    tb = [b + 1.1 for b in blinks]

    def blink_at(tt, bl):
        for b in bl:
            if 0 <= tt - b < 0.16:
                return 1 - abs((tt - b) / 0.08 - 1)
        return 0

    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    mr = mt = 0.0
    run_ph = walk_ph = 0.0
    for f in range(len(amp)):
        tt = f / FPS
        k = 0
        for i, (a, _) in enumerate(segs):
            if tt >= a - 0.2:
                k = i
        a, b = segs[k]
        end = segs[k + 1][0] - 0.2 if k + 1 < len(segs) else total
        p = max(0.0, min(1.0, (tt - a + 0.2) / max(0.5, end - a + 0.2)))
        cam, shot, (rx, rpose, rmood), (tx, tmood, tmove) = scene(k, p)
        speaking = a <= tt <= b
        mr += ((amp[f] if speaking and S[k]["who"] == "rabbit" else 0) - mr) * 0.6
        mt += ((amp[f] if speaking and S[k]["who"] == "tortoise" else 0) - mt) * 0.6
        run_ph += 0.62
        walk_ph += 0.16
        v = sky.copy()
        c = strip(clouds, cam * 0.08 + tt * 12)
        v.paste(c, (0, 80), c)
        c = strip(hills, cam * 0.25)
        v.paste(c, (0, 1250), c)
        c = strip(trees, cam * 0.55)
        v.paste(c, (0, 1450), c)
        v.paste(strip(ground, cam), (0, 1950))
        d = ImageDraw.Draw(v, "RGBA")
        if -400 < START - cam < W + 400:
            start_line(d, START - cam)
        if -600 < TREE - cam < W + 600:
            big_tree(d, TREE - cam)
        if -600 < F1 - cam < W + 600:
            finish(d, F1 - cam, F2 - cam)
        rblink = 1.0 if (rpose == "sleep" and rmood != "proud") else blink_at(tt, blinks)
        if k == 4:
            rblink = max(rblink, 0.55 if mr < 0.1 else 0.3)
        hx, hy = rabbit(d, rx - cam, rpose, rmood, rblink, mr, tt, run_ph)
        if rpose == "run":
            dust(d, rx - cam, tt, 1.0)
        if rpose == "sleep" and rmood == "calm":
            zzz(d, hx, hy - 60, tt)
        if tx is not None:
            tortoise(d, tx - cam, tmood, blink_at(tt, tb), mt, tt, walk_ph, tmove)
        cx, cy, z = shot
        z *= 1 + 0.04 * ease(p)
        cw, ch = W / z, H / z
        x0 = min(max(cx - cw / 2, 0), W - cw)
        y0 = min(max(cy - ch / 2, 0), H - ch)
        frame = v.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((OW, OH), Image.BILINEAR)
        arr = np.asarray(frame)
        fade = min(1.0, tt / 0.4, (total - tt) / 1.0)
        if fade < 0.999:
            arr = (arr.astype(np.uint16) * int(max(0, fade) * 256) >> 8).astype(np.uint8)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close()
    ff.wait()
    print("done", out, round(total, 1), "s")


if __name__ == "__main__":
    main()
