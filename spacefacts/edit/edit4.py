"""Cosmic Fact Zone: CINEMATIC edits (Masab 21 Dec: views come but no subscribers, topics/edits look childish;
make it feel for adults, add hype, pick BIG topics).
Look: full-frame 9:16, letterbox, film grain + vignette, condensed heavy captions (Anton, OFL) that slam in on
the beat, punch-in + shake + chromatic split on every cut, dark NCS phonk. Own renders only: black hole with
lensed stars + accretion disk, pulsar with beams, spiral galaxy, giant stars (Solar System Scope sun texture tinted).
Usage: python spacefacts/edit/edit4.py <n from edits4.json> [music url]
"""
import json, math, os, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit as E      # noqa: E402
import edit2 as E2    # noqa: E402

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
CX, CY = W / 2, 820.0
BAR = 120                       # letterbox
FONT_A = os.path.join(HERE, "fonts", "Anton-Regular.ttf")
FONT_B = os.path.join(HERE, "fonts", "Oswald.ttf")
_f = {}


def font(p, s):
    k = (p, s)
    if k not in _f:
        _f[k] = ImageFont.truetype(p, s)
    return _f[k]


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(((XX - W / 2) / (W * 0.75)) ** 2 + ((YY - H / 2) / (H * 0.62)) ** 2, 0, 1))[..., None]
_rng = np.random.default_rng(3)
GRAIN = [(_rng.standard_normal((H // 2, W // 2)).astype(np.float32) * 0.018) for _ in range(6)]


# ---------------- bodies ----------------
def tinted(name, col):
    if name not in E._tex:
        base = E.texture("sun")
        lum = base.mean(axis=2, keepdims=True)
        E._tex[name] = np.clip(lum * np.array(col, np.float32) * 1.6, 0, 1)
    return name


def glow(img, cx, cy, r, col, k=2.2, amp=1.0):
    x0, x1 = int(max(0, cx - k * 3 * r)), int(min(W, cx + k * 3 * r))
    y0, y1 = int(max(0, cy - k * 3 * r)), int(min(H, cy + k * 3 * r))
    if x1 <= x0 or y1 <= y0:
        return
    d = np.sqrt((XX[y0:y1, x0:x1] - cx) ** 2 + (YY[y0:y1, x0:x1] - cy) ** 2) / max(r, 1)
    img[y0:y1, x0:x1] += (amp * np.exp(-np.clip(d - 1, 0, None) / k * 2.2) * (d > 0.98))[..., None] * np.array(col)


def star(img, kind, cx, cy, r, t):
    col = {"red": (1.0, 0.42, 0.18), "blue": (0.62, 0.78, 1.0), "white": (0.95, 0.97, 1.0), "sun": (1.0, 0.75, 0.35)}[kind]
    glow(img, cx, cy, r, col, 1.4, 0.9)
    if kind == "sun":
        E.draw_sphere(img, "sun", cx, cy, r, t * 0.2)
    else:
        E.draw_sphere(img, tinted("star_" + kind, col), cx, cy, r, t * 0.2, light=(0, 0, 1))
        y0, y1 = int(max(0, cy - r)), int(min(H, cy + r))
        x0, x1 = int(max(0, cx - r)), int(min(W, cx + r))
        if y1 > y0 and x1 > x0:
            d = np.sqrt((XX[y0:y1, x0:x1] - cx) ** 2 + (YY[y0:y1, x0:x1] - cy) ** 2) / r
            img[y0:y1, x0:x1] += (np.clip(1 - d, 0, 1) ** 0.5 * 0.35)[..., None] * np.array(col)


def blackhole(img, cx, cy, r, t, incl=0.22):
    """Lensed star field + accretion disk + photon ring + black shadow (radius r)."""
    bg = img.copy()
    dx, dy = XX - cx, YY - cy
    d2 = dx * dx + dy * dy + 1.0
    te2 = (2.2 * r) ** 2
    f = 1 - te2 / d2                       # source = image - thetaE^2/theta (vector)
    sx = np.clip(cx + dx * f, 0, W - 1).astype(np.int32)
    sy = np.clip(cy + dy * f, 0, H - 1).astype(np.int32)
    img[:] = bg[sy, sx]
    d = np.sqrt(d2)
    ang = np.arctan2(dy, dx)
    # disk in its own plane (seen almost edge-on)
    py = dy / incl
    rd = np.sqrt(dx * dx + py * py) / r
    th = np.arctan2(py, dx)
    band = (rd > 1.7) & (rd < 3.8)
    bright = np.where(band, (1.7 / np.maximum(rd, 1e-3)) ** 1.6, 0) * (1 + 0.65 * np.cos(th))      # doppler side
    bright *= (0.85 + 0.15 * np.sin(rd * 9 - t * 2.5 + th * 2) ** 2) * np.clip((3.8 - rd) / 1.2, 0, 1)
    hot = np.clip(1.9 - rd * 0.3, 0, 1)[..., None]
    dcol = hot * np.array([1.0, 0.95, 0.85]) + (1 - hot) * np.array([1.0, 0.5, 0.12])
    front = dy > 0
    back = ~front
    # lensed image of the far side: arc above (and a faint one below) the shadow
    arc = np.exp(-((d / r - 1.32) / 0.16) ** 2) * (0.55 + 0.45 * np.clip(-dy / d, 0, 1)) * 1.4
    arc += np.exp(-((d / r - 1.06) / 0.035) ** 2) * 1.2                                           # photon ring
    img += (bright * back)[..., None] * dcol * 0.9
    img += arc[..., None] * np.array([1.0, 0.72, 0.35])
    img[d < r] = 0
    img += (bright * front * (d > r * 0.98))[..., None] * dcol * 1.1
    glow(img, cx, cy, r * 1.1, (1.0, 0.55, 0.2), 1.6, 0.25)


GAL = None


def galaxy_pts():
    global GAL
    if GAL is None:
        rng = np.random.default_rng(11)
        n = 70000
        arm = rng.integers(0, 2, n)
        rr = rng.gamma(2.0, 0.22, n)
        th = np.log(rr + 0.05) / 0.32 + arm * math.pi + rng.normal(0, 0.28, n) / (rr + 0.3)
        x, y = rr * np.cos(th), rr * np.sin(th)
        nb = 20000
        bx, by = rng.normal(0, 0.12, nb), rng.normal(0, 0.12, nb)
        x, y = np.concatenate([x, bx]), np.concatenate([y, by])
        warm = np.concatenate([np.clip(1 - rr * 1.4, 0, 1), np.ones(nb)])
        col = warm[:, None] * np.array([1.0, 0.85, 0.6]) + (1 - warm[:, None]) * np.array([0.55, 0.7, 1.0])
        GAL = (x, y, col * rng.uniform(0.3, 1.0, len(x))[:, None])
    return GAL


def galaxy(img, cx, cy, scale, t, rot=0.0, incl=0.45, amp=1.0):
    x, y, col = galaxy_pts()
    a = rot + t * 0.08
    xr, yr = x * math.cos(a) - y * math.sin(a), (x * math.sin(a) + y * math.cos(a)) * incl
    px = ((cx + xr * scale) / 2).astype(np.int32)
    py = ((cy + yr * scale) / 2).astype(np.int32)
    m = (px >= 0) & (px < W // 2) & (py >= 0) & (py < H // 2)
    acc = np.zeros((H // 2, W // 2, 3), np.float32)
    np.add.at(acc, (py[m], px[m]), col[m] * 0.5 * amp)
    a8 = Image.fromarray((np.clip(acc, 0, 1) * 255).astype(np.uint8))
    soft = np.asarray(a8.filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255.0
    sharp = np.asarray(a8, np.float32) / 255.0
    up = np.repeat(np.repeat(soft * 1.8 + sharp * 0.7, 2, 0), 2, 1)
    img += up
    glow(img, cx, cy, scale * 0.06, (1.0, 0.85, 0.6), 2.5, 0.9)


def pulsar(img, cx, cy, r, t):
    ph = t * 2.4
    dx, dy = XX - cx, YY - cy
    d = np.sqrt(dx * dx + dy * dy) + 1
    ang = np.arctan2(dy, dx)
    beam = np.zeros((H, W), np.float32)
    for k in (0, math.pi):
        da = np.angle(np.exp(1j * (ang - (ph + k))))
        beam += np.exp(-(da / (0.05 + 18 / d)) ** 2) * np.clip(1 - d / 1400, 0, 1)
    img += beam[..., None] * np.array([0.55, 0.75, 1.0]) * 1.3
    star(img, "blue", cx, cy, r, t * 8)
    glow(img, cx, cy, r, (0.7, 0.85, 1.0), 3.0, 1.2)


# ---------------- shots ----------------
def scene(sh, lt, dur, zsub=1.0):
    kind, a = sh["scene"], sh.get("args", {})
    z = (1 + a.get("push", 0.12) * lt / dur) * zsub
    img = E.background(lt * 0.4 + a.get("seed", 0), drift=(4, 2))
    img *= 0.8
    if kind == "blackhole":
        blackhole(img, CX, CY, a.get("r", 120) * z, lt, a.get("incl", 0.22))
    elif kind == "galaxy":
        galaxy(img, CX, CY, a.get("scale", 520) * z, lt, a.get("rot", 0.0), a.get("incl", 0.45))
        if a.get("marker"):
            p = Image.new("RGBA", (W, H))
    elif kind == "collide":
        k = lt / dur
        galaxy(img, CX - 330 + 120 * k, CY - 120 + 40 * k, 360 * z, lt, 0.3, 0.42)
        galaxy(img, CX + 340 - 120 * k, CY + 160 - 40 * k, 300 * z, lt, 2.1, 0.75, 0.8)
    elif kind == "pulsar":
        pulsar(img, CX, CY, a.get("r", 40) * z, lt)
    elif kind == "star":
        star(img, a.get("kind", "red"), CX, CY + a.get("dy", 0), a.get("r", 300) * z, lt)
    elif kind == "vs":   # tiny Sun next to a giant
        star(img, a.get("kind", "red"), CX + a.get("gx", 380), CY, a.get("r", 900) * z, lt)
        star(img, "sun", CX - 300, CY + 40, a.get("sr", 10) * z, lt)
    elif kind == "planet":
        tmp = np.zeros_like(img)
        E.draw_sphere(tmp, a["body"], CX, CY, a.get("r", 330) * z, 1 + lt * 0.5)
        m = tmp.sum(axis=2, keepdims=True) > 0
        tmp = tmp * a.get("dim", 1.0)
        if a.get("ice"):
            tmp = tmp.mean(axis=2, keepdims=True) * np.array([0.75, 0.88, 1.1])
        img[:] = np.where(m, tmp, img)
    return img


def caption(lay, sh, lt):
    s = 1 + 0.55 * math.exp(-lt * 16)
    big = sh.get("text", "")
    hl = sh.get("hl", "")
    size = int(sh.get("size", 128) * s)
    f = font(FONT_A, size)
    d = ImageDraw.Draw(lay)
    lines = big.split("\n")
    y = 1300 - (len(lines) - 1) * size * 0.55
    for ln in lines:
        words = ln.split(" ")
        wsp = d.textlength(" ", font=f)
        tot = sum(d.textlength(w, font=f) for w in words) + wsp * (len(words) - 1)
        x = (W - tot) / 2
        for w in words:
            col = (255, 214, 0) if hl and w.strip(".,!?").upper() in [h.strip(".,!?") for h in hl.upper().split()] else (255, 255, 255)
            d.text((x, y), w, font=f, fill=col, stroke_width=max(3, size // 22), stroke_fill=(0, 0, 0))
            x += d.textlength(w, font=f) + wsp
        y += size * 1.08
    sub = sh.get("sub", "")
    if sub and lt > 0.18:
        fb = font(FONT_B, 54)
        tw = d.textlength(sub, font=fb)
        d.text(((W - tw) / 2, y + 22), sub, font=fb, fill=(235, 235, 235), stroke_width=3, stroke_fill=(0, 0, 0))


CUT = [1.6]
ZS = [1.0, 1.35, 0.78, 1.6, 1.15]


def plan(ed, period):
    cut = period
    while cut < 0.8:
        cut *= 2
    CUT[0] = cut * 2          # camera change inside a long (narrated) shot every 2 beats
    seq, t = [], 0.0
    hook = ed.get("hook_len", 1.9)
    durs = ed.get("_durs")
    for i, it in enumerate(ed["shots"]):
        if durs:   # narrated: shot lasts as long as its line (+ a breath)
            d = durs[i] + 0.3
        else:
            d = hook if i == 0 else (cut * it.get("beats", 2) if i < len(ed["shots"]) - 1 else max(2.6, cut * 3))
        seq.append((t, d, "c", it))
        t += d
    drop = seq[1][0] if len(seq) > 1 else hook
    return seq, drop, t


def frame(sh, t):
    start, dur, _, it = sh
    lt = t - start
    sub = int(lt / CUT[0]) if dur > CUT[0] * 1.5 else 0
    slt = lt - sub * CUT[0]
    img = scene(it, lt, dur, ZS[sub % len(ZS)])
    # punch-in + shake on every cut (shot start and camera changes)
    k = math.exp(-slt * 9) if (start > 0 or sub > 0) else 0.0
    if k > 0.02:
        sc = 1 + 0.10 * k
        pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        w2, h2 = int(W * sc), int(H * sc)
        pil = pil.resize((w2, h2), Image.BILINEAR)
        ox = (w2 - W) // 2 + int(18 * k * math.sin(lt * 80))
        oy = (h2 - H) // 2 + int(12 * k * math.cos(lt * 65))
        img = np.asarray(pil.crop((ox, oy, ox + W, oy + H)), np.float32) / 255.0
        if lt < 0.12:   # chromatic split
            sh_px = int(10 * k)
            img = img.copy()
            img[..., 0] = np.roll(img[..., 0], sh_px, 1)
            img[..., 2] = np.roll(img[..., 2], -sh_px, 1)
    # grade: crush blacks, warm highlights, vignette, grain
    img = np.clip(img, 0, 1.4)
    img = img / (1 + img * 0.35) * 1.25
    img = img * VIG
    g = GRAIN[int(t * FPS) % len(GRAIN)]
    img = img + np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
    img[:BAR] = 0
    img[H - BAR:] = 0
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    caption(lay, it, lt)
    d = ImageDraw.Draw(lay)
    tf = font(FONT_B, 30)
    tt = "COSMIC FACT ZONE"
    d.text(((W - d.textlength(tt, font=tf)) / 2, H - BAR + 42), tt, font=tf, fill=(180, 180, 180))
    return img, [lay]


def main():
    eds = json.load(open(os.path.join(os.path.dirname(HERE), "edits4.json")))
    n = int(sys.argv[1])
    ed = next(x for x in eds if x["n"] == n)
    E2.plan, E2.frame_at, E2.FLASH = plan, frame, False
    E2.WATER = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # own footer instead of the meme watermark
    ms = json.load(open(os.path.join(HERE, "music.json")))
    pick = ms[ed.get("music", 5)]
    url = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else pick["url"]
    os.makedirs(E2.OUT, exist_ok=True)
    local = os.path.join(E2.OUT, "track.mp3")
    if not (os.environ.get("KEEP_TRACK") and os.path.exists(local)):
        subprocess.run(["curl", "-sL", "--retry", "3", "-o", local, url], check=True)
    voice = ed.get("voice")
    if voice:   # one TTS clip per shot; shot lengths follow the lines
        durs, clips = [], []
        for i, it in enumerate(ed["shots"]):
            mp = os.path.join(E2.OUT, f"vo{i}.mp3")
            subprocess.run(["edge-tts", "--voice", voice, "--rate", ed.get("rate", "+6%"), "--pitch", ed.get("pitch", "-4Hz"),
                            "--text", it["say"], "--write-media", mp], check=True)
            dd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp],
                                      capture_output=True, text=True).stdout.strip())
            durs.append(dd)
            clips.append(mp)
        ed["_durs"] = durs
    v = E2.make(ed, local)
    if voice:
        seq, _, total = plan(ed, 0.5)
        ins, flt = [], []
        for i, (c, sh) in enumerate(zip(clips, seq)):
            ins += ["-i", c]
            ms_ = int(sh[0] * 1000) + 120
            flt.append(f"[{i + 1}:a]adelay={ms_}|{ms_},aformat=channel_layouts=stereo,volume=1.6[v{i}]")
        mix = "".join(f"[v{i}]" for i in range(len(clips)))
        flt.append(f"{mix}amix=inputs={len(clips)}:normalize=0[vo]")
        flt.append("[0:a]volume=0.12[mu]")
        flt.append("[mu][vo]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-13:TP=-1[a]")
        out = os.path.join(E2.OUT, "video_vo.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", v] + ins + ["-filter_complex", ";".join(flt), "-map", "0:v",
                        "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out], check=True)
        os.replace(out, v)
    m = E2.meta(ed)
    m["description"] += "\n\nMusic: " + pick["credit"] + "\nMusic provided by NoCopyrightSounds\nFonts: Anton, Oswald (SIL OFL)."
    json.dump(m, open(os.path.join(E2.OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("made edit4", n, ed["title"])


if __name__ == "__main__":
    main()
