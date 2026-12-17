"""Cosmic Fact Zone "visual edit" Shorts (Masab 15 Dec): ~12 s, our own 3D-rendered planets,
meme text with emoji, own synthesized beat. No stock clips, no voice.

Planet textures: Solar System Scope (CC BY 4.0, credited in the description).
Usage: python spacefacts/edit/edit.py [n]   -> spacefacts/out/video.mp4 + meta.json
"""
import json, math, os, subprocess, sys, urllib.request, wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
OUT = os.path.join(DIR, "out")
TEX = os.path.join(HERE, "tex")
W, H, FPS = 1080, 1920, 30
TEX_URL = "https://www.solarsystemscope.com/textures/download/2k_{}.jpg"
TEX_NAME = {"earth": "earth_daymap", "moon": "moon", "mars": "mars", "jupiter": "jupiter", "saturn": "saturn",
            "venus": "venus_atmosphere", "mercury": "mercury", "uranus": "uranus", "neptune": "neptune", "sun": "sun"}
RADIUS = {"sun": 696340, "mercury": 2440, "venus": 6052, "earth": 6371, "moon": 1737, "mars": 3390,
          "jupiter": 69911, "saturn": 58232, "uranus": 25362, "neptune": 24622}
TILT = {"earth": 23.4, "mars": 25.2, "jupiter": 3.1, "saturn": 26.7, "uranus": 97.8, "neptune": 28.3,
        "venus": 2.6, "moon": 6.7, "mercury": 0.0, "sun": 7.25}
FONT_BOLD = next((p for p in ["/usr/share/fonts/truetype/noto/NotoSans-Black.ttf",
                              "/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf",
                              "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
                              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if os.path.exists(p)), None)
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


# ---------- textures ----------
_tex = {}


def texture(body):
    if body in _tex:
        return _tex[body]
    os.makedirs(TEX, exist_ok=True)
    p = os.path.join(TEX, body + ".jpg")
    if os.path.exists(p):
        try:
            Image.open(p).verify()
            assert os.path.getsize(p) > 100000
        except Exception:  # noqa: BLE001  (a broken/HTML download: fetch again)
            os.remove(p)
    if not os.path.exists(p):
        name = TEX_NAME[body]
        repos = (("Haavasma/Unity_Solar_System", "master", "Assets/Textures/"),
                 ("computationalcore/worldline-kinematics", "main", "apps/web/public/textures/"),
                 ("scottforge/whiteout-extreme", "main", "assets/textures/"),
                 ("ObludaNo1/solar-system", "master", "resources/"),
                 ("HexPerson/HexEngine", "main", "Content/EngineData/Textures/"))
        srcs = []
        for r, br, path in repos:
            srcs += [f"https://media.githubusercontent.com/media/{r}/{br}/{path}2k_{name}.jpg",
                     f"https://raw.githubusercontent.com/{r}/{br}/{path}2k_{name}.jpg"]
        srcs.append(TEX_URL.format(name))
        for u in srcs:
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                data = urllib.request.urlopen(req, timeout=40).read()
                if len(data) < 100000:      # hotlink placeholder / LFS pointer, not a real 2k map
                    raise ValueError(f"only {len(data)} bytes")
                open(p, "wb").write(data)
                Image.open(p).verify()
                print("texture", body, "from", u)
                break
            except Exception as e:  # noqa: BLE001
                print("texture source failed", body, u[:60], type(e).__name__)
                if os.path.exists(p):
                    os.remove(p)
        if not os.path.exists(p):
            raise RuntimeError("no texture for " + body)
    a = np.asarray(Image.open(p).convert("RGB").resize((2048, 1024)), dtype=np.float32) / 255.0
    _tex[body] = a
    return a


# ---------- drawing ----------
def stars(seed=7):
    rng = np.random.default_rng(seed)
    n = 900
    return rng.uniform(0, W * 1.4, n), rng.uniform(0, H * 1.4, n), rng.uniform(0.25, 1.0, n), rng.uniform(0, 6.28, n)


STARS = stars()


def background(t, drift=(8, 4)):
    img = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    img[:] = (np.array([0.02, 0.01, 0.06]) * (1 - yy) + np.array([0.01, 0.02, 0.05]) * yy)[:, :, None].transpose(0, 2, 1)
    xs, ys, b, ph = STARS
    x = ((xs - drift[0] * t) % (W * 1.4)).astype(int)
    y = ((ys - drift[1] * t) % (H * 1.4)).astype(int)
    m = (x < W) & (y < H)
    tw = b * (0.75 + 0.25 * np.sin(ph + t * 3))
    img[y[m], x[m]] = np.maximum(img[y[m], x[m]], tw[m, None])
    return img


def draw_sphere(img, body, cx, cy, r, rot, light=(-0.55, -0.35, 0.76)):
    """Textured, lit sphere (radius r px) centred at (cx, cy); rot = spin angle in radians."""
    if r < 0.6:
        return
    x0, x1 = int(max(0, cx - r - 2)), int(min(W, cx + r + 3))
    y0, y1 = int(max(0, cy - r - 2)), int(min(H, cy + r + 3))
    if x1 <= x0 or y1 <= y0:
        return
    if body == "sun":   # glow first, so it sits behind the disc
        gx0, gx1 = int(max(0, cx - 1.6 * r)), int(min(W, cx + 1.6 * r))
        gy0, gy1 = int(max(0, cy - 1.6 * r)), int(min(H, cy + 1.6 * r))
        if gx1 > gx0 and gy1 > gy0:
            gx, gy = np.meshgrid(np.arange(gx0, gx1), np.arange(gy0, gy1))
            d = np.sqrt((gx - cx) ** 2 + (gy - cy) ** 2) / r
            g = np.clip(1.6 - d, 0, 0.6)[..., None] ** 2 * 1.4
            img[gy0:gy1, gx0:gx1] += g * np.array([1.0, 0.55, 0.15])
    X, Y = np.meshgrid((np.arange(x0, x1) + 0.5 - cx) / r, (np.arange(y0, y1) + 0.5 - cy) / r)
    d2 = X * X + Y * Y
    inside = d2 < 1.0
    if not inside.any():
        return
    Z = np.sqrt(np.clip(1 - d2, 0, 1))
    tl = math.radians(TILT.get(body, 0))
    # tilt around the view axis
    xr, yr = X * math.cos(tl) - Y * math.sin(tl), X * math.sin(tl) + Y * math.cos(tl)
    lat = np.arcsin(np.clip(-yr, -1, 1))
    lon = np.arctan2(xr, Z) + rot
    tex = texture(body)
    th, tw_ = tex.shape[:2]
    u = ((lon / (2 * math.pi) + 0.5) % 1.0 * (tw_ - 1)).astype(int)
    v = ((0.5 - lat / math.pi) * (th - 1)).astype(int).clip(0, th - 1)
    col = tex[v, u]
    if body == "sun":
        shade = (0.75 + 0.45 * Z)[..., None]
        col = np.clip(col * shade * 1.25 + 0.08, 0, 1)
    else:
        L = np.array(light) / np.linalg.norm(light)
        lam = np.clip(X * L[0] + Y * L[1] + Z * L[2], 0, 1)
        col = col * (0.06 + 1.05 * lam[..., None])
        rim = (np.clip(1 - Z, 0, 1) ** 3 * 0.35 * lam)[..., None]
        col = col + rim * np.array([0.4, 0.6, 1.0])
    edge = np.clip((1.0 - np.sqrt(d2)) * r, 0, 1)[..., None]   # 1 px anti-alias
    reg = img[y0:y1, x0:x1]
    a = edge * inside[..., None]
    reg[:] = reg * (1 - a) + col * a


# ---------- text ----------
_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT_BOLD, size) if FONT_BOLD else ImageFont.load_default()
    return _fonts[size]


def _is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or o in (0xFE0F, 0x200D)


def text_layer(lines, size=78):
    """RGBA image of centred bold white text with black outline; emoji drawn in colour."""
    canvas = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    try:
        ef = ImageFont.truetype(EMOJI_FONT, 109)
    except Exception:  # noqa: BLE001
        ef = None
    y = 10
    for line in lines:
        # split into runs of text / emoji
        runs, cur, cur_e = [], "", None
        for ch in line:
            e = _is_emoji(ch)
            if cur and e != cur_e:
                runs.append((cur, cur_e))
                cur = ""
            cur, cur_e = cur + ch, e
        if cur:
            runs.append((cur, cur_e))
        widths = []
        for s, e in runs:
            if e:
                widths.append(int(size * 1.15 * len([c for c in s if ord(c) >= 0x2600 and c not in "️‍"])))
            else:
                widths.append(int(d.textlength(s, font=font(size))))
        x = (W - sum(widths)) // 2
        for (s, e), wdt in zip(runs, widths):
            if e and ef:
                for c in s:
                    if c in "️‍":
                        continue
                    em = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
                    ImageDraw.Draw(em).text((0, 0), c, font=ef, embedded_color=True)
                    em = em.crop(em.getbbox() or (0, 0, 1, 1)).resize((int(size * 1.05), int(size * 1.05)))
                    canvas.alpha_composite(em, (x, y + int(size * 0.1)))
                    x += int(size * 1.15)
            else:
                d.text((x, y), s, font=font(size), fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
                x += wdt
        y += int(size * 1.35)
    return canvas


def wrap(s, size=78, maxw=980):
    words, lines, cur = s.split(), [], ""
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font(size)) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


# ---------- scenes ----------
def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def render_shot(img, shot, t):
    """t = seconds since the shot started."""
    kind = shot["type"]
    bodies = shot["bodies"]
    dur = shot["dur"]
    spin = shot.get("spin", 0.6)     # radians per second (display speed, not real)
    if kind == "spin":   # one body, big, centred; optional zoom-in
        b = bodies[0]
        z0, z1 = shot.get("zoom", (0.36, 0.44))
        r = W * (z0 + (z1 - z0) * ease(t / dur))
        draw_sphere(img, b, W / 2, H * 0.56, r, t * spin)
    elif kind == "versus":   # same scale, side by side, the smaller one first fills, camera pulls back
        a, b = bodies
        ra, rb = RADIUS[a], RADIUS[b]
        big = max(ra, rb)
        k_end = (W * 0.86) / (2 * ra + 2 * rb + 0.1 * big)           # both fit
        k_start = (W * 0.62) / (2 * ra)                               # first body fills
        k = k_start * (k_end / k_start) ** ease((t - 0.3) / max(0.5, dur * 0.55))
        gap = 0.05 * big
        xa = W / 2 - k * (ra + rb + gap) / 2 - k * (rb - ra) / 2
        xb = xa + k * (ra + rb + gap)
        # camera follows the first body until the second arrives
        focus = ease((t - 0.3) / max(0.5, dur * 0.55))
        shift = (W / 2 - xa) * (1 - focus)
        cy = H * 0.58
        draw_sphere(img, a, xa + shift, cy, k * ra, t * spin)
        draw_sphere(img, b, xb + shift, cy, k * rb, t * spin * 0.5)
    elif kind == "lineup":   # several bodies in a row, zoom out from the first to the last
        rs = [RADIUS[b] for b in bodies]
        gap = 0.25 * min(rs)
        xs, acc = [], 0.0
        for r_ in rs:
            xs.append(acc + r_)
            acc += 2 * r_ + gap
        total = acc - gap
        p = ease(t / (dur * 0.6))                      # zoom out fast, then hold so the end can be read
        first = xs[-2] + rs[-2] if len(rs) > 2 else 2 * rs[0]   # start where the previous shot ended
        k0 = (W * (0.85 if len(rs) > 2 else 0.7)) / first
        k1 = min((W * 0.9) / total, (H * 0.45) / (2 * max(rs)))
        k = k0 * (k1 / k0) ** p
        cxw = (first / 2) * (1 - p) + (total / 2) * p
        cy = H * 0.58
        for b, x_, r_ in zip(bodies, xs, rs):
            draw_sphere(img, b, W / 2 + (x_ - cxw) * k, cy, r_ * k, t * spin)
    elif kind == "orbit":   # small body circling a big one
        a, b = bodies
        R = W * 0.3
        draw_sphere(img, a, W / 2, H * 0.58, R, t * spin * 0.3)
        ang = t * shot.get("orbit", 1.2)
        ox, oz = math.cos(ang) * W * 0.42, math.sin(ang)
        rb = R * shot.get("ratio", 0.27) * (1 + 0.12 * oz)
        if oz < 0:
            draw_sphere(img, b, W / 2 + ox, H * 0.58 - oz * 60, rb, t * spin)
            draw_sphere(img, a, W / 2, H * 0.58, R, t * spin * 0.3)
        else:
            draw_sphere(img, b, W / 2 + ox, H * 0.58 - oz * 60, rb, t * spin)


def make(edit, out_dir=OUT):
    os.makedirs(out_dir, exist_ok=True)
    shots = edit["shots"]
    total = sum(s["dur"] for s in shots)
    nframes = int(total * FPS)
    video = os.path.join(out_dir, "video.mp4")
    audio = os.path.join(out_dir, "beat.wav")
    hits = []
    acc = 0.0
    caps = []    # (start, end, layer)
    for s in shots:
        for i, (ct, txt) in enumerate(s.get("text", [])):
            st = acc + ct
            nxt = s["text"][i + 1][0] + acc if i + 1 < len(s["text"]) else acc + s["dur"]
            caps.append((st, nxt, text_layer(wrap(txt)), txt))
            hits.append(st)
        acc += s["dur"]
    beat(total, hits, audio, edit.get("bpm", 128))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                           video], stdin=subprocess.PIPE)
    brand = text_layer(["Cosmic Fact Zone"], 40)
    for fi in range(nframes):
        t = fi / FPS
        acc, shot = 0.0, shots[-1]
        for s in shots:
            if t < acc + s["dur"]:
                shot = s
                break
            acc += s["dur"]
        img = background(t)
        render_shot(img, shot, t - acc)
        frame = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        for st, en, layer, _ in caps:
            if st <= t < en:
                pop = 1.0 + 0.18 * max(0.0, 1 - (t - st) / 0.15)     # quick pop-in
                lay = layer if pop == 1.0 else layer.resize((int(W * pop), int(700 * pop)))
                frame.alpha_composite(lay, (int((W - lay.width) / 2), int(250 - (lay.height - 700) / 2)))
        frame.alpha_composite(brand, (0, H - 260))
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")
    return video


# ---------- own beat (no music licence needed) ----------
def beat(total, hits, path, bpm=128, sr=44100):
    n = int(total * sr) + sr
    t = np.arange(n) / sr
    out = np.zeros(n, np.float32)
    spb = 60.0 / bpm
    rng = np.random.default_rng(3)

    def add(at, sig):
        i = int(at * sr)
        j = min(n, i + len(sig))
        if i < n:
            out[i:j] += sig[: j - i]

    k_t = np.arange(int(0.35 * sr)) / sr
    kick = np.sin(2 * np.pi * (45 * k_t + 90 * (1 - np.exp(-k_t * 30)) / 30)) * np.exp(-k_t * 9)
    hat_t = np.arange(int(0.05 * sr)) / sr
    hat = rng.normal(0, 1, len(hat_t)) * np.exp(-hat_t * 90) * 0.12
    cb_t = np.arange(int(0.22 * sr)) / sr
    cow = (np.sign(np.sin(2 * np.pi * 562 * cb_t)) + np.sign(np.sin(2 * np.pi * 845 * cb_t))) * np.exp(-cb_t * 18) * 0.06
    notes = [0, 0, 3, 0, 5, 3, 0, -2]          # dark minor riff (semitones)
    beats = int(total / spb) + 2
    for b in range(beats):
        at = b * spb
        if b % 2 == 0:
            add(at, kick * 0.9)
        if b % 4 == 3:
            add(at + spb / 2, kick * 0.6)
        add(at, hat)
        add(at + spb / 2, hat * 0.7)
        if b % 2 == 1:
            add(at, rng.normal(0, 1, int(0.12 * sr)) * np.exp(-np.arange(int(0.12 * sr)) / sr * 30) * 0.25)  # clap
        f = 1.0 * 2 ** (notes[b % 8] / 12)
        c = (np.sign(np.sin(2 * np.pi * 562 * f * cb_t)) + np.sign(np.sin(2 * np.pi * 845 * f * cb_t))) * np.exp(-cb_t * 18) * 0.05
        add(at + spb / 2, c)
    # 808 sub on every bar
    for b in range(0, beats, 4):
        s_t = np.arange(int(spb * 3.5 * sr)) / sr
        f0 = 49 * 2 ** (notes[(b // 4) % 8] / 12)
        add(b * spb, np.sin(2 * np.pi * f0 * s_t) * np.exp(-s_t * 1.2) * 0.45)
    # boom on each text change
    b_t = np.arange(int(0.9 * sr)) / sr
    boom = np.sin(2 * np.pi * (38 * b_t + 70 * (1 - np.exp(-b_t * 8)) / 8)) * np.exp(-b_t * 3.5) * 0.8
    for h in hits:
        if h > 0.05:
            add(h, boom)
    out = np.tanh(out * 1.3) * 0.9
    fade = int(0.4 * sr)
    out[-fade:] *= np.linspace(1, 0, fade)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((out * 32767).astype(np.int16).tobytes())


def meta(edit):
    tags = ["space", "space facts", "planets", "solar system", "astronomy", "universe", "science", "space edit",
            "planet comparison", "shorts"] + edit.get("tags", [])
    desc = (edit.get("desc", "") + "\n\nCosmic Fact Zone: the universe in 15 seconds. Follow for more!\n\n"
            "Planet textures: Solar System Scope (CC BY 4.0). Music: original.\n#space #planets #astronomy #shorts")
    return {"n": edit["n"], "title": edit["title"][:100], "description": desc.strip(),
            "tags": list(dict.fromkeys(tags))[:18]}


def main():
    edits = json.load(open(os.path.join(DIR, "edits.json")))
    used_p = os.path.join(DIR, "edits_used.json")
    used = json.load(open(used_p)) if os.path.exists(used_p) else []
    force = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else None
    if force is not None:
        e = next(x for x in edits if x["n"] == force)
    else:
        left = [x for x in edits if x["n"] not in used]
        if not left:
            sys.exit("all edits used: add more to spacefacts/edits.json")
        e = left[0]
        json.dump(used + [e["n"]], open(used_p, "w"))
    make(e)
    json.dump(meta(e), open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("made edit", e["n"], e["title"])


if __name__ == "__main__":
    main()
