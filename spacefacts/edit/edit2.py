"""Cosmic Fact Zone meme edits v2 (structure studied from Masab's screen recordings, 15 Dec):
 0-~6 s  : meme chat. White caption bar, black bold italic "Earth:\\nI'm the only habitable one.. 😎",
           one body per line, slow spin + push-in, quiet part of the track.
 ~6 s    : "POV: These {planets}.." (one red word) lands exactly on the music DROP.
 6-15 s  : fast cuts on every beat: zoom-ins, labelled pairs, planet grid, warp stars, coloured info text.
 Ends where it started, so the Short loops.
Own renders only (Solar System Scope textures, CC BY 4.0). Music: tracks Masab picked (free licence),
cut to the drop automatically.
Usage: python spacefacts/edit/edit2.py [n] [music_file]
"""
import glob, json, math, os, random, subprocess, sys, wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit as E   # sphere renderer + textures  # noqa: E402

W, H, FPS = 1080, 1920, 30
VY0, VS = 560, 1080            # visual square: y 560..1640
BAR_Y0 = 372                   # white caption bar 372..560
HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
OUT = os.path.join(DIR, "out")
MUSIC = os.path.join(HERE, "music")


def _f(names, size):
    for n in names:
        for d in ("/usr/share/fonts/truetype/liberation/", "/usr/share/fonts/truetype/noto/",
                  "/usr/share/fonts/truetype/liberation2/", "/usr/share/fonts/truetype/dejavu/"):
            if os.path.exists(d + n):
                return ImageFont.truetype(d + n, size)
    return ImageFont.load_default()


CAP_FONT = lambda s: _f(["LiberationSans-BoldItalic.ttf", "NotoSans-BoldItalic.ttf", "DejaVuSans-BoldOblique.ttf"], s)  # noqa: E731
LAB_FONT = lambda s: _f(["LiberationSans-Bold.ttf", "NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf"], s)  # noqa: E731
try:
    EMO = ImageFont.truetype(E.EMOJI_FONT, 109)
except Exception:  # noqa: BLE001
    EMO = None


def emoji_img(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=EMO, embedded_color=True)
    bb = em.getbbox()
    return em.crop(bb).resize((size, size)) if bb else None


def rich_line(draw_img, y, text, font, size, fill=(0, 0, 0), stroke=0, stroke_fill=(0, 0, 0)):
    """Centred line; {word} = red, [word] = green, emoji in colour."""
    runs, cur, col = [], "", fill
    i = 0
    while i < len(text):
        c = text[i]
        if c in "{[" and text.find("}" if c == "{" else "]", i) > 0:
            if cur:
                runs.append((cur, col))
            j = text.find("}" if c == "{" else "]", i)
            runs.append((text[i + 1:j], (235, 30, 30) if c == "{" else (40, 230, 60)))
            cur, i = "", j + 1
            continue
        if E._is_emoji(c):
            if cur:
                runs.append((cur, col))
                cur = ""
            if c not in "️‍":
                runs.append((c, "EMOJI"))
            i += 1
            continue
        cur += c
        i += 1
    if cur:
        runs.append((cur, col))
    d = ImageDraw.Draw(draw_img)
    widths = [int(size * 1.1) if col == "EMOJI" else int(d.textlength(s, font=font)) for s, col in runs]
    x = (W - sum(widths)) // 2
    for (s, col), wd in zip(runs, widths):
        if col == "EMOJI":
            if EMO:
                em = emoji_img(s, int(size * 0.95))
                if em:
                    draw_img.alpha_composite(em, (int(x + 2), int(y + size * 0.08)))
        else:
            d.text((x, y), s, font=font, fill=col, stroke_width=stroke, stroke_fill=stroke_fill)
        x += wd


def caption_bar(l1, l2):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(img).rectangle([0, BAR_Y0, W, VY0], fill=(255, 255, 255, 255))
    f = CAP_FONT(58)
    rich_line(img, BAR_Y0 + 22, l1, f, 58)
    rich_line(img, BAR_Y0 + 96, l2, f, 58)
    return img


def overlay_text(lines, y, size=52, stroke=6):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = LAB_FONT(size)
    for k, ln in enumerate(lines):
        rich_line(img, y + k * int(size * 1.2), ln, f, size, fill=(255, 255, 255), stroke=stroke)
    return img


def labels(items, size=40):
    """items: [(x, y, text)] white bold labels (centred on x)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = LAB_FONT(size)
    for x, y, t in items:
        w = d.textlength(t, font=f)
        d.text((x - w / 2, y), t, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    return img


WATER = None
FLASH = True      # white hit-flash on every cut (template "chat"); other templates bring their own transitions


def watermark():
    global WATER
    if WATER is None:
        WATER = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(WATER)
        f = LAB_FONT(26)
        t = "COSMIC FACT ZONE"
        d.text(((W - d.textlength(t, font=f)) / 2, VY0 + VS - 70), t, font=f, fill=(255, 255, 255, 150))
    return WATER


NAMES = {"sun": "SUN", "earth": "EARTH", "moon": "MOON", "mars": "MARS", "jupiter": "JUPITER", "saturn": "SATURN",
         "venus": "VENUS", "mercury": "MERCURY", "uranus": "URANUS", "neptune": "NEPTUNE"}
CX, CY = W / 2, VY0 + VS / 2


# ---------- shots: each returns (rgb float frame, [overlay RGBA images]) for local time t in [0, dur) ----------
SPECIAL = {"blackhole": "BLACK HOLE", "pulsar": "NEUTRON STAR", "galaxy": "MILKY WAY", "redgiant": "BETELGEUSE",
           "bluestar": "BLUE GIANT"}
NAMES.update(SPECIAL)


def draw_body(img, body, cx, cy, r, t):
    """Planets via the texture renderer; deep-space objects (Masab 21 Dec: bigger topics) via edit4's renderers."""
    if body not in SPECIAL:
        E.draw_sphere(img, body, cx, cy, r, t)
        return
    import edit4 as E4
    if body == "blackhole":
        E4.blackhole(img, cx, cy, r * 0.42, t)
    elif body == "pulsar":
        E4.pulsar(img, cx, cy, r * 0.22, t)
    elif body == "galaxy":
        E4.galaxy(img, cx, cy, r * 1.5, t)
    else:
        E4.star(img, "red" if body == "redgiant" else "blue", cx, cy, r * 0.9, t)


def sh_body(body, t, dur, r0, r1, spin=0.35, cy=CY, label=None):
    img = E.background(t * 0.5)
    r = r0 * (r1 / r0) ** E.ease(t / dur) if r0 > 0 else r1
    draw_body(img, body, CX, cy, r, t * spin + 1.0)
    ov = [labels([(CX, cy - r - 70, label)], 46)] if label else []
    return img, ov


def sh_pair(a, b, t, dur):
    img = E.background(t * 0.5)
    ra, rb = E.RADIUS[a], E.RADIUS[b]
    k = (VS * 0.62) / (2 * max(ra, rb)) * (1 + 0.08 * t / dur)
    pa, pb = k * ra, k * rb
    gap = 60
    tot = 2 * pa + 2 * pb + gap
    xa = CX - tot / 2 + pa
    xb = xa + pa + gap + pb
    E.draw_sphere(img, a, xa, CY + 40, max(pa, 18), t * 0.5)
    E.draw_sphere(img, b, xb, CY + 40, max(pb, 18), t * 0.5 + 2)
    top = CY + 40 - max(pa, pb, 18) - 80
    cl = lambda x: min(W - 110, max(110, x))  # noqa: E731
    return img, [labels([(cl(xa), top, NAMES[a].title()), (cl(xb), top, NAMES[b].title())], 44)]


def sh_grid(bodies, t, dur):
    img = E.background(t * 0.5)
    bs = (list(dict.fromkeys(bodies)) * 9)[:9]
    items = []
    s = 1 + 0.06 * t / dur
    for i, b in enumerate(bs):
        gx, gy = CX + (i % 3 - 1) * 330 * s, CY + (i // 3 - 1) * 320 * s - 10
        E.draw_sphere(img, b, gx, gy, 105 * s, t * 0.8 + i)
        items.append((gx, gy + 118 * s, NAMES[b].title()))
    return img, [labels(items, 28)]


def sh_warp(t, dur, seed=1):
    img = np.zeros((H, W, 3), np.float32)
    rng = np.random.default_rng(seed)
    pil = Image.fromarray((img * 255).astype(np.uint8))
    d = ImageDraw.Draw(pil)
    n = 260
    ang = rng.uniform(0, 6.283, n)
    r0 = rng.uniform(10, 500, n)
    v = 1 + 9 * (t / dur)
    for a, rr in zip(ang, r0):
        rs = rr * v
        re = rs * (1.08 + 0.12 * v)
        b = int(min(255, 120 + 30 * v))
        d.line([(CX + math.cos(a) * rs, CY + math.sin(a) * rs), (CX + math.cos(a) * re, CY + math.sin(a) * re)],
               fill=(b, b, 255), width=3)
    img = np.asarray(pil, np.float32) / 255.0
    g = np.exp(-((np.arange(W) - CX)[None, :] ** 2 + (np.arange(H) - CY)[:, None] ** 2) / (2 * 60.0 ** 2))
    img = img + g[..., None] * np.array([0.8, 0.85, 1.0])
    return img, []


# ---------- music ----------
def load_wav(path, sr=22050):
    tmp = os.path.join(OUT, "m.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), tmp], check=True)
    w = wave.open(tmp)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x, sr


def analyse(path):
    """-> (drop time s, beat period s, beat phase s)"""
    x, sr = load_wav(path)
    hop = 512
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    fps = sr / hop
    win = int(2 * fps)
    best, drop = -1, 6.0
    for i in range(int(4 * fps), len(e) - int(9 * fps)):
        g = e[i:i + win].mean() - e[i - win:i].mean()
        if g > best:
            best, drop = g, i / fps
    on = np.clip(np.diff(e), 0, None)
    seg = on[int(drop * fps): int((drop + 8) * fps)]
    seg = seg - seg.mean()
    ac = np.correlate(seg, seg, "full")[len(seg) - 1:]
    lags = np.arange(len(ac)) / fps
    m = (lags > 0.25) & (lags < 0.9)
    period = float(lags[m][np.argmax(ac[m])]) if m.any() else 0.45
    # snap drop to the strongest onset within +-0.15 s
    i0 = int((drop - 0.15) * fps)
    i1 = int((drop + 0.15) * fps)
    if i1 > i0 > 0:
        drop = (i0 + int(np.argmax(on[i0:i1]))) / fps
    print(f"music: drop {drop:.2f}s, beat {period:.3f}s ({60 / period:.0f} bpm)")
    return drop, period


# ---------- build ----------
def plan(edit, period):
    """List of (start, dur, kind, args)."""
    chat = edit["chat"]
    cl = edit.get("chat_len", 2.5)   # Masab 15 Dec: a bit slower, so viewers can read
    seq, t = [], 0.0
    for body, who, line in chat:
        seq.append((t, cl, "chat", (body, who, line)))
        t += cl
    drop = t + 0.9
    seq.append((t, 0.9, "pov", tuple(edit["pov"])))
    t = drop
    cut = period
    while cut < 0.65:         # ~0.5-0.7 s per shot (Masab: first sample, just a little slower)
        cut *= 2
    main = edit.get("main") or [chat[0][0]]
    # Masab 17 Dec: ONLY bodies this edit is about (main + the chat characters). No generic planet grid /
    # unrelated pairs: the reference video was for editing style, not for copying its shots.
    rel = list(dict.fromkeys(main + [c[0] for c in chat]))
    mont = []
    for m in main:
        if m in SPECIAL:   # no size pairs for these: drawn sizes are not to scale
            mont += [("zoom", (m,)), ("spin", (m,)), ("close", (m,))]
        else:
            mont += [("zoom", (m,)), ("pair", (m, "earth" if m != "earth" else "moon")), ("spin", (m,))]
    mont += [("warp", ())]
    if edit.get("grid"):   # the 9-planet grid only where the edit is about all planets
        mont += [("grid", (main + ["earth", "jupiter", "saturn", "mars", "neptune", "venus", "uranus", "moon", "mercury"],))]
    mont += [("pair", (main[0], o)) for o in rel if o != main[0] and o not in ("earth", "moon") and main[0] not in SPECIAL and o not in SPECIAL]
    mont += [("zoom", (o,)) for o in rel if o != main[0] and (main[0] in SPECIAL or o in SPECIAL)]
    mont += [("close", (main[0],)), ("zoom", (main[0],)), ("spin", (main[0],)), ("close", (main[0],))]
    end = t + edit.get("montage_len", 9.0)
    info_d = max(2.2, 3 * cut)          # the final comparison/info shot always gets its full time (never cut off)
    k = 0
    while t + cut <= end - info_d + 0.05 and k < len(mont):
        kind, args = mont[k]
        d = cut
        seq.append((t, d, kind, args))
        t += d
        k += 1
    seq.append((t, end - t, "info", (main[0], edit["info"])))
    t = end
    return seq, drop, t


def frame_at(sh, t):
    start, dur, kind, args = sh
    lt = t - start
    ov = []
    if kind == "chat":
        body, who, line = args
        img, _ = sh_body(body, lt, dur, VS * 0.36, VS * 0.40, spin=0.25)
        ov.append(caption_bar(who, line))
    elif kind == "pov":
        img, _ = sh_body(args[2] if len(args) > 2 else "earth", lt, dur, VS * 0.05, VS * 0.25, spin=0.6)
        ov.append(caption_bar(args[0], args[1]))
    elif kind == "zoom":
        img, ov = sh_body(args[0], lt, dur, VS * 0.12, VS * 0.46, spin=0.9, label=NAMES[args[0]])
    elif kind == "spin":
        img, ov = sh_body(args[0], lt, dur, VS * 0.55, VS * 0.6, spin=1.6)
    elif kind == "close":   # surface close-up of the same body, slow drift
        img, ov = sh_body(args[0], lt, dur, VS * 1.3, VS * 1.15, spin=0.5, cy=CY + VS * 0.45)
    elif kind == "pair":
        img, ov = sh_pair(args[0], args[1], lt, dur)
    elif kind == "grid":
        img, ov = sh_grid(args[0], lt, dur)
    elif kind == "warp":
        img, ov = sh_warp(lt, dur)
    elif kind == "info":
        img, _ = sh_body(args[0], lt, dur, VS * 0.30, VS * 0.33, spin=0.4, cy=CY - 60)
        ov.append(overlay_text(args[1], VY0 + VS - 300, 50))
        ov.append(caption_bar("Subscribe for a new", "planet edit every day 🪐"))   # Masab 20 Dec: subs CTA (YouTube button says Subscribe)
    else:
        img = E.background(t)
    # keep only the visual square; everything else black (like the reference layout)
    img[:VY0] = 0
    img[VY0 + VS:] = 0
    return img, ov


def make(edit, music=None):
    os.makedirs(OUT, exist_ok=True)
    period, drop_m = 0.45, None
    if music:
        drop_m, period = analyse(music)
    seq, drop_v, total = plan(edit, period)
    audio = os.path.join(OUT, "music.wav")
    if music:
        off = drop_m - drop_v
        pre = max(0.0, -off)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0.0, off):.3f}", "-i", music, "-t", f"{total:.3f}",
                        "-af", f"adelay={int(pre * 1000)}|{int(pre * 1000)},afade=t=out:st={total - 0.25:.2f}:d=0.25,loudnorm=I=-12:TP=-1",
                        "-ar", "44100", "-ac", "2", audio], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{total:.3f}",
                        audio], check=True)
    video = os.path.join(OUT, "video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                           video], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        t = fi / FPS
        sh = next((s for s in seq if s[0] <= t < s[0] + s[1]), seq[-1])
        img, ov = frame_at(sh, t)
        fr = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        # quick white flash on every cut after the drop (the "hit" feel)
        if FLASH and t >= drop_v and t - sh[0] < 2 / FPS:
            box = (0, VY0, W, VY0 + VS)
            fr.paste(Image.blend(fr.crop(box), Image.new("RGBA", (W, VS), (255, 255, 255, 255)), 0.35), box)
        for o in ov:
            fr.alpha_composite(o)
        fr.alpha_composite(watermark())
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")
    return video


def meta(edit):
    tags = ["space", "space facts", "planets", "solar system", "astronomy", "universe", "science", "space edit",
            "planet comparison", "shorts"] + edit.get("tags", [])
    desc = (edit.get("desc", "") + "\n\nCosmic Fact Zone. Subscribe for a new planet edit every day!\n\n"
            "Planet textures: Solar System Scope (CC BY 4.0).\n#space #planets #astronomy #shorts")
    return {"n": edit["n"], "title": edit["title"][:100], "description": desc.strip(),
            "tags": list(dict.fromkeys(tags))[:18]}


def main():
    edits = json.load(open(os.path.join(DIR, "edits2.json")))
    used_p = os.path.join(DIR, "edits_used.json")
    used = json.load(open(used_p)) if os.path.exists(used_p) else []
    force = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else None
    if force is not None:
        e = next(x for x in edits if x["n"] == force)
    else:
        left = [x for x in edits if x["n"] not in used]
        if not left:
            sys.exit("all edits used: add more to spacefacts/edits2.json")
        import variety   # Masab 20 Dec: never the same / near-same Short, different planet each time
        e = variety.choose(left)
        if e is None:
            sys.exit("variety: every left edit repeats a used one or the last planet: add NEW edits to spacefacts/edits2.json")
        json.dump(used + [e["n"]], open(used_p, "w"))
        variety.record(e)
    music = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
    credit = os.environ.get("MUSIC_CREDIT", "")
    if music and music.startswith("http"):
        os.makedirs(OUT, exist_ok=True)
        local = os.path.join(OUT, "track.mp3")
        subprocess.run(["curl", "-sL", "--retry", "3", "-o", local, music], check=True)
        music = local
    if music is None and os.path.exists(os.path.join(HERE, "music.json")):
        ms = json.load(open(os.path.join(HERE, "music.json")))
        pick = ms[0]   # Masab liked COM BOTA (first sample)
        music, credit = pick["url"], credit or pick["credit"]
        os.makedirs(OUT, exist_ok=True)
        local = os.path.join(OUT, "track.mp3")
        subprocess.run(["curl", "-sL", "--retry", "3", "-o", local, music], check=True)
        music = local
    if music is None:
        tracks = sorted(glob.glob(os.path.join(MUSIC, "*.mp3")) + glob.glob(os.path.join(MUSIC, "*.wav")))
        music = random.Random(e["n"]).choice(tracks) if tracks else None
    print("music:", music)
    make(e, music)
    m = meta(e)
    if credit:   # NCS: free on YouTube with this credit
        m["description"] += "\n\nMusic: " + credit + "\nMusic provided by NoCopyrightSounds"
    json.dump(m, open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("made edit", e["n"], e["title"])


if __name__ == "__main__":
    main()
