"""Cosmic Fact Zone: more edit TEMPLATES (Masab 17 Dec: every edit looked the same, only the planet changed).
Each template has its own hook, structure, transitions and pacing. Same quality bar as the Sun edit
(readable hook ~2.5 s, music drop on the reveal, beat cuts >= ~0.65 s, final info shot never cut).

  whatif  : "What if planets replaced our Moon?" sky + horizon scene, bodies grow on each beat,
            camera shake + punch-zoom transitions, real angular sizes, ends back on the real Moon (loop).
  rank    : countdown ranking (#5 -> #1) with a myth hook, whip-pan slide transitions, slam-in rank
            numbers, colour-coded stat, persistent title bar.
Usage: python spacefacts/edit/edit3.py <n from edits3.json> [music url]
"""
import json, math, os, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit as E      # noqa: E402
import edit2 as E2    # noqa: E402

W, H, VY0, VS, CX, CY = E2.W, E2.H, E2.VY0, E2.VS, E2.CX, E2.CY
NAMES = E2.NAMES


def beat_cut(period, lo=0.65):
    c = period
    while c < lo:
        c *= 2
    return c


# ---------------- template: whatif (sky) ----------------
HZ = VY0 + VS - 210           # horizon line
MOON_R = 18.0                 # Moon's radius in px at its real distance


def _ground():
    g = np.zeros((H, W), bool)
    xs = np.arange(W)
    hill = HZ + 28 * np.sin(xs / 140.0) + 16 * np.sin(xs / 53.0 + 1.3) + 10 * np.sin(xs / 23.0)
    g[np.arange(H)[:, None] > hill[None, :]] = True
    return g


GROUND = None
LIGHTS = [(int(x), int(HZ + 60 + (x * 37) % 120)) for x in range(40, W, 61)]


def _ring(img, cx, cy, r, front, tilt=0.28):
    """Saturn's rings as a flat lit annulus (inner 1.24 r, outer 2.27 r)."""
    ro = 2.27 * r
    x0, x1 = int(max(0, cx - ro)), int(min(W, cx + ro + 1))
    y0, y1 = int(max(VY0, cy - ro * tilt - 2)), int(min(VY0 + VS, cy + ro * tilt + 3))
    if x1 <= x0 or y1 <= y0:
        return
    X, Y = np.meshgrid(np.arange(x0, x1) - cx, (np.arange(y0, y1) - cy) / tilt)
    d = np.sqrt(X * X + Y * Y) / r
    band = (d > 1.24) & (d < 2.27) & (~((d > 1.95) & (d < 2.02)))     # Cassini gap
    band &= (Y > 0) if front else (Y <= 0)
    if not front:   # back half is hidden behind the planet disc
        band &= ~((X * X + ((np.arange(y0, y1) - cy)[:, None]) ** 2) < r * r)
    a = (0.75 * (0.6 + 0.4 * np.cos(d * 9.0)) * band)[..., None]
    col = np.array([0.85, 0.74, 0.55])
    reg = img[y0:y1, x0:x1]
    reg[:] = reg * (1 - a) + col * a


def planet(img, body, cx, cy, r, rot, light=(-0.55, -0.35, 0.76)):
    if body == "saturn":
        _ring(img, cx, cy, r, False)
    E.draw_sphere(img, body, cx, cy, r, rot, light=light)
    if body == "saturn":
        _ring(img, cx, cy, r, True)


def sky(t, shake=(0, 0)):
    img = np.zeros((H, W, 3), np.float32)
    yy = np.clip((np.arange(H) - VY0) / (HZ - VY0), 0, 1)[:, None]
    img[:] = (np.array([0.01, 0.015, 0.06]) * (1 - yy) + np.array([0.09, 0.12, 0.30]) * yy)[:, None, :]
    xs, ys, b, ph = E.STARS
    x, y = xs.astype(int) % W, (ys.astype(int) % VS) + VY0
    m = y < HZ - 40
    img[y[m], x[m]] = np.maximum(img[y[m], x[m]], (b[m] * 0.6 * (0.8 + 0.2 * np.sin(ph[m] + 3 * t)))[:, None])
    return img


def sh_sky(body, lt, dur, fx=True):
    global GROUND
    if GROUND is None:
        GROUND = _ground()
    k = math.exp(-lt * 9) if fx else 0.0
    dx, dy = 22 * k * math.sin(lt * 70), 14 * k * math.cos(lt * 55)
    img = sky(lt)
    ratio = E.RADIUS[body] / E.RADIUS["moon"]
    r = MOON_R * ratio * (1 + 0.10 * k) * (1 + 0.03 * lt / max(dur, 0.1))
    cy = HZ - 330 if r < 150 else HZ - r * 0.55 + 20
    planet(img, body, CX + dx, cy + dy, r, 1.0 + lt * 0.15, light=(-0.75, -0.2, 0.6))
    img[GROUND] = np.array([0.012, 0.012, 0.02])
    for (lx, ly) in LIGHTS:
        img[ly:ly + 5, lx:lx + 4] = np.array([1.0, 0.8, 0.4])
    return img


def plan_whatif(ed, period):
    cut = beat_cut(period)
    seq, t = [], 0.0
    hook = ed.get("hook_len", 2.8)
    seq.append((t, hook, "sky_hook", ("moon", ed["hook"])))
    t += hook
    drop = t
    for i, b in enumerate(ed["bodies"]):
        d = cut * (2 if i >= len(ed["bodies"]) - 2 else 1)
        if i == len(ed["bodies"]) - 1:
            d = max(d, 3.0)   # the biggest one holds, with its info
        seq.append((t, d, "sky", (b, i == len(ed["bodies"]) - 1, ed)))
        t += d
    seq.append((t, 2.2, "sky_end", ("moon", ed["end"])))
    t += 2.2
    return seq, drop, t


def frame_whatif(sh, t):
    start, dur, kind, args = sh
    lt = t - start
    ov = []
    if kind == "sky_hook":
        img = sh_sky("moon", lt, dur, fx=False)
        ov.append(E2.caption_bar(*args[1]))
    elif kind == "sky_end":
        img = sh_sky("moon", lt, dur, fx=True)
        ov.append(E2.caption_bar(*args[1]))
    else:
        body, last, ed = args
        img = sh_sky(body, lt, dur)
        ratio = E.RADIUS[body] / E.RADIUS["moon"]
        ov.append(E2.caption_bar(ed["bar"][0], ed["bar"][1]))
        lab = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        E2.rich_line(lab, VY0 + 40, NAMES[body], E2.LAB_FONT(74), 74, fill=(255, 255, 255), stroke=6)
        E2.rich_line(lab, VY0 + 130, f"[{ratio:.1f}x] bigger than the Moon", E2.LAB_FONT(44), 44,
                     fill=(255, 255, 255), stroke=5)
        if last and lt > 0.9:
            for k, ln in enumerate(ed["info"]):
                E2.rich_line(lab, VY0 + VS - 330 + k * 66, ln, E2.LAB_FONT(54), 54, fill=(255, 255, 255), stroke=6)
        ov.append(lab)
    img[:VY0] = 0
    img[VY0 + VS:] = 0
    return img, ov


# ---------------- template: rank (countdown) ----------------
def plan_rank(ed, period):
    cut = beat_cut(period)
    seq, t = [], 0.0
    for who, line, body in ed["chat"]:
        d = ed.get("chat_len", 2.5)
        seq.append((t, d, "chat", (body, who, line)))
        t += d
    drop = t
    seq.append((t, cut * 2, "rank_title", (ed,)))
    t += cut * 2
    if ed.get("ref"):   # Masab 17 Dec: show Earth first as the reference, then the countdown
        seq.append((t, cut * 3, "rank", (dict(ed["ref"], rank=""), False, ed)))
        t += cut * 3
    items = ed["items"]
    for i, it in enumerate(items):
        d = cut * 2 if i < len(items) - 1 else max(3.2, cut * 4)
        seq.append((t, d, "rank", (it, i == len(items) - 1, ed)))
        t += d
    return seq, drop, t


def _bigtext(img, x, y, txt, size, fill, stroke=8, anchor="la"):
    d = ImageDraw.Draw(img)
    d.text((x, y), txt, font=E2.LAB_FONT(size), fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)


def frame_rank(sh, t):
    start, dur, kind, args = sh
    lt = t - start
    ov = []
    if kind == "chat":
        body, who, line = args
        img, _ = E2.sh_body(body, lt, dur, VS * 0.36, VS * 0.40, spin=0.25)
        ov.append(E2.caption_bar(who, line))
    elif kind == "rank_title":
        ed = args[0]
        img = E.background(t * 0.5)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        s = 1 + 0.25 * math.exp(-lt * 10)
        E2.rich_line(lay, CY - 120, ed["title_big"][0], E2.LAB_FONT(int(84 * s)), int(84 * s), fill=(255, 255, 255), stroke=7)
        E2.rich_line(lay, CY + 10, ed["title_big"][1], E2.LAB_FONT(int(84 * s)), int(84 * s), fill=(255, 255, 255), stroke=7)
        ov.append(E2.caption_bar(*ed["bar"]))
        ov.append(lay)
    else:
        it, last, ed = args
        img = E.background(t * 0.5)
        slide = 1 - E.ease(lt / 0.16)
        px = CX + 130 + 900 * slide
        r = VS * (0.27 if not last else 0.30) * (1 + 0.04 * lt / dur)
        planet(img, it["body"], px, CY + 40, r * (0.62 if it["body"] == "saturn" else 1), 1.0 + lt * 0.6)
        if slide > 0.02:   # whip-pan motion blur
            sq = img[VY0:VY0 + VS]
            acc = sq.copy()
            for k in range(1, 6):
                acc += np.roll(sq, int(-40 * k * slide), axis=1)
            img[VY0:VY0 + VS] = acc / 6
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        s = 1 + 0.9 * math.exp(-lt * 14)
        nm = it.get("name", NAMES[it["body"]])
        if it["rank"]:
            _bigtext(lay, 70, VY0 + 70, it["rank"], int(200 * s), (255, 214, 0), 10)
            _bigtext(lay, 70, VY0 + 70 + int(220 * s), nm, 58, (255, 255, 255), 6)
        else:
            _bigtext(lay, 70, VY0 + 90, nm, 70, (255, 255, 255), 7)
            if it.get("sub"):
                _bigtext(lay, 70, VY0 + 180, it["sub"], 44, (255, 214, 0), 5)
        col = tuple(it.get("col", (255, 255, 255)))
        _bigtext(lay, CX, VY0 + VS - 230, it["stat"], 96 if last else 86, col, 9, anchor="ma")
        if last and lt > 1.0:
            E2.rich_line(lay, VY0 + VS - 110, ed["info"], E2.LAB_FONT(48), 48, fill=(255, 255, 255), stroke=6)
        ov.append(E2.caption_bar(*ed["bar"]))
        ov.append(lay)
    img[:VY0] = 0
    img[VY0 + VS:] = 0
    return img, ov


# ---------------- template: guess (quiz) ----------------
def plan_guess(ed, period):
    cut = beat_cut(period)
    seq, t = [], 0.0
    look = ed.get("look_len", 2.7)
    rev = max(1.3, 2 * cut)
    drop = look
    for i, b in enumerate(ed["bodies"]):
        seq.append((t, look, "guess", (b, i, ed)))
        t += look
        seq.append((t, rev, "reveal", (b, i, ed)))
        t += rev
    return seq, drop, t


def frame_guess(sh, t):
    start, dur, kind, args = sh
    lt = t - start
    b, i, ed = args
    ov = []
    img = E.background(t * 0.5)
    if kind == "guess":   # extreme close-up drifting, slowly pulling out; countdown 3-2-1
        # Masab 17 Dec: the close-up was too close to guess -> whole planet, far away, slowly coming closer
        r = VS * (0.20 + 0.06 * E.ease(lt / dur))
        planet(img, b, CX, CY + 40, r * (0.62 if b == "saturn" else 1), 1.0 + lt * 0.4)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        k = 3 - min(2, int(lt / (dur / 3)))
        ph = (lt % (dur / 3)) / (dur / 3)
        sz = int(190 * (1 + 0.5 * math.exp(-ph * 12)))
        _bigtext(lay, CX, VY0 + VS - 60 - sz, str(k), sz, (255, 255, 255), 10, anchor="ma")   # below the planet, never over it
        _bigtext(lay, CX, VY0 + 40, f"PLANET {i + 1}/{len(ed['bodies'])}", 54, (255, 214, 0), 6, anchor="ma")
        ov.append(E2.caption_bar(*(ed["hook"] if i == 0 else ed["bar"])))
        ov.append(lay)
    else:
        k = math.exp(-lt * 9)
        planet(img, b, CX, CY + 40, VS * 0.34 * (0.62 if b == "saturn" else 1) * (1 + 0.12 * k), 1.0 + lt * 0.5)
        if lt < 2 / E2.FPS:
            img[VY0:VY0 + VS] = img[VY0:VY0 + VS] * 0.6 + 0.4
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _bigtext(lay, CX, VY0 + 50, NAMES[b] + "!", 96, (60, 235, 80), 9, anchor="ma")
        if ed.get("facts"):
            E2.rich_line(lay, VY0 + VS - 170, ed["facts"][i], E2.LAB_FONT(46), 46, fill=(255, 255, 255), stroke=6)
        ov.append(E2.caption_bar(*ed["bar"]))
        ov.append(lay)
    img[:VY0] = 0
    img[VY0 + VS:] = 0
    return img, ov


TEMPLATES = {"guess": (plan_guess, frame_guess), "whatif": (plan_whatif, frame_whatif), "rank": (plan_rank, frame_rank)}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    eds = json.load(open(os.path.join(os.path.dirname(here), "edits3.json")))
    used_p = os.path.join(os.path.dirname(here), "edits3_used.json")
    used = json.load(open(used_p)) if os.path.exists(used_p) else []
    if len(sys.argv) > 1 and sys.argv[1]:
        n = int(sys.argv[1])
    else:   # scheduled run: next unused edit in queue order (the order rotates templates)
        # only edits Masab approved on Telegram ("approved": true) ever go out on their own
        left = [x["n"] for x in eds if x["n"] not in used and x.get("approved")]
        if not left:
            sys.exit("edits3 queue empty")
        import variety   # Masab 20 Dec: never the same / near-same Short, different planet each time
        pick = variety.choose([x for x in eds if x["n"] in left])
        if pick is None:
            sys.exit("edits3: every left edit repeats a used one or the last planet")
        n = pick["n"]
        variety.record(pick)
    ed = next(x for x in eds if x["n"] == n)
    pl, fr = TEMPLATES[ed["tpl"]]
    E2.plan, E2.frame_at, E2.FLASH = pl, fr, False
    ms = json.load(open(os.path.join(here, "music.json")))
    pick = ms[ed.get("music", 0)]
    url = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else pick["url"]
    credit = os.environ.get("MUSIC_CREDIT") or pick["credit"]
    os.makedirs(E2.OUT, exist_ok=True)
    local = os.path.join(E2.OUT, "track.mp3")
    if not (os.environ.get("KEEP_TRACK") and os.path.exists(local)):
        subprocess.run(["curl", "-sL", "--retry", "3", "-o", local, url], check=True)
    E2.make(ed, local)
    m = E2.meta(ed)
    m["description"] += "\n\nMusic: " + credit + "\nMusic provided by NoCopyrightSounds"
    json.dump(m, open(os.path.join(E2.OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if not (len(sys.argv) > 1 and sys.argv[1]):
        json.dump(used + [n], open(used_p, "w"))
    print("made edit3", n, ed["tpl"], ed["title"])


if __name__ == "__main__":
    main()
