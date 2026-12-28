"""Moving pictures for build.py: depth camera (2.5D), animated maps, graphics (bars, timeline, earth layers) and big on-screen words."""
import json, math, os, re, urllib.request
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080
MODEL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx"
GOLD, WHITE, RED, INK = (240, 196, 92), (255, 250, 238), (196, 52, 40), (18, 26, 32)
_s = None


def font(n, s, w=600):
    f = ImageFont.truetype(f"{D}/brand/{n}.ttf", int(s)); f.set_variation_by_axes([w]); return f


ease = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, x)))
out3 = lambda x: 1 - (1 - min(1.0, max(0.0, x))) ** 3


def depth(im, cache):
    """near = 1, far = 0, quarter size; None when the model cannot be fetched"""
    global _s
    if _s is None:
        try:
            import onnxruntime as ort
            p = f"{cache}/depth.onnx"
            if not os.path.exists(p):
                b = urllib.request.urlopen(urllib.request.Request(MODEL, headers={"User-Agent": "DocumentaryBuilder/1.0"}), timeout=180).read(); open(p, "wb").write(b)
            _s = ort.InferenceSession(p, providers=["CPUExecutionProvider"]); print("depth model ready", flush=True)
        except Exception as e:
            print("NO DEPTH MODEL, flat camera:", repr(e)[:200], flush=True); _s = False
    if _s is False:
        return None
    h, w = im.shape[:2]; x = cv2.resize(im, (518, 294), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32); d = _s.run(None, {_s.get_inputs()[0].name: x})[0].squeeze()
    a, b = np.percentile(d, (2, 98)); d = np.clip((d - a) / (b - a + 1e-6), 0, 1).astype(np.float32); d = cv2.resize(d, (w // 4, h // 4))
    return cv2.GaussianBlur(cv2.dilate(d, np.ones((9, 9))), (0, 0), 5)


GX, GY = np.meshgrid((np.arange(W // 4, dtype=np.float32) + .5) * 4 - .5, (np.arange(H // 4, dtype=np.float32) + .5) * 4 - .5)


def camera(im, dep, k, u):
    """push in, pull out, pan right, pan left; near things move more than far ones"""
    h, w = im.shape[:2]; k %= 4; z0, z1 = ((1.0, 1.12), (1.12, 1.0), (1.08, 1.08), (1.08, 1.08))[k]; q = max(W * (z0 + (z1 - z0) * u) / w, W / w, H / h)
    ox, oy = (w * q - W) * (.5, .5, u, 1 - u)[k], (h * q - H) * .45
    if dep is None:
        return cv2.warpAffine(im, np.float32([[q, 0, -ox], [0, q, -oy]]), (W, H), flags=cv2.INTER_LINEAR)
    x, y = (GX + ox) / q, (GY + oy) / q; e = u * 2 - 1; d = cv2.remap(dep, x / 4, y / 4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - .5
    if k < 2:
        g = d * (-.05 * e * (1 if k == 0 else -1)); x = x + (x - w / 2) * g; y = y + (y - h * .5) * g
    else:
        x = x + d * (20 * e * (1 if k == 2 else -1))
    return cv2.remap(im, cv2.resize(x, (W, H)), cv2.resize(y, (W, H)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Map:
    """whole country, then the camera flies to the place and a marker pulses"""
    Z = 2.3

    def __init__(s, v):
        la, lo, s.label = v[2:].split(",", 2); la, lo = float(la), float(lo); g = json.load(open(D + "/brand/map.json")); S = 2; w, h = W * S, H * S
        k = h / 6.4; cx, cy = -8.0 + 1.7, 39.55; xy = lambda x, y: ((x - cx) * math.cos(math.radians(39.6)) * k + w / 2, (cy - y) * k + h / 2)
        im = Image.new("RGB", (w, h), (20, 40, 52)); d = ImageDraw.Draw(im)
        for x in range(-14, 2):
            d.line([xy(x, 30), xy(x, 46)], fill=(27, 49, 61), width=2)
        for y in range(34, 46):
            d.line([xy(-16, y), xy(4, y)], fill=(27, 49, 61), width=2)
        sh = Image.new("L", (w // 4, h // 4), 0); e = ImageDraw.Draw(sh)
        for p in g["Portugal"]:
            e.polygon([(a / 4 + 5, b / 4 + 7) for a, b in (xy(*q) for q in p)], fill=170)
        for c, col in (("Morocco", (46, 58, 56)), ("France", (46, 58, 56)), ("Spain", (56, 68, 64))):
            for p in g[c]:
                if p:
                    d.polygon([xy(*q) for q in p], fill=col, outline=(18, 32, 40), width=5)
        im.paste((8, 14, 18), mask=Image.fromarray(cv2.GaussianBlur(np.asarray(sh), (0, 0), 7)).resize((w, h)))
        for p in g["Portugal"]:
            d.polygon([xy(*q) for q in p], fill=(202, 172, 112), outline=(250, 226, 170), width=6)
        d.text((xy(-5.9, 40.6)[0], xy(0, 40.4)[1]), "ESPANHA", font=font("title", 104, 500), fill=(100, 116, 112))
        s.im = np.asarray(im); s.p = [t / S for t in xy(lo, la)]; s.f = font("title", 84, 700)

    def frame(s, u, t):
        e = ease((t - .5) / 2.6); z = 1.02 * (s.Z / 1.02) ** e + .012 * t; tx, ty = W * .40, H * .52; px, py = s.p
        cx = px * z + (W / 2 - W / 2 * z) * 1; cy = py * z + H / 2 - H / 2 * z; ox = (1 - e) * (W / 2 - W / 2 * z) + e * (tx - px * z); oy = (1 - e) * (H / 2 - H / 2 * z) + e * (ty - py * z)
        ox = min(0, max(W - W * z, ox)); oy = min(0, max(H - H * z, oy))
        f = cv2.warpAffine(s.im, np.float32([[z / 2, 0, ox], [0, z / 2, oy]]), (W, H), flags=cv2.INTER_AREA if z < 2 else cv2.INTER_LINEAR); x, y = px * z + ox, py * z + oy; im = Image.fromarray(f); d = ImageDraw.Draw(im, "RGBA")
        for q in (0, .5):
            r = ((t * .6 + q) % 1); R = 24 + 110 * r; d.ellipse((x - R, y - R, x + R, y + R), outline=(255, 90, 70, int(210 * (1 - r))), width=6)
        d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(255, 246, 226, 255)); d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=RED + (255,)); o = out3((t - 1.6) / .6)
        if o > 0:
            tw = d.textlength(s.label, font=s.f); X = x + 62 - 30 * (1 - o); a = int(255 * o); d.rounded_rectangle((X, y - 66, X + tw + 56, y + 62), 10, fill=(14, 22, 28, int(225 * o))); d.rectangle((X, y - 66, X + 9, y + 62), fill=RED + (a,)); d.text((X + 30, y - 58), s.label, font=s.f, fill=WHITE + (a,))
        return np.asarray(im)


def backdrop(im):
    if im is None:
        im = np.full((H, W, 3), 40, np.uint8)
    b = cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(b, (0, 0), 6); b = cv2.resize(b, (W, H)); return (b * np.float32([.38, .42, .46])).astype(np.uint8)


class Graphic:
    """g:bars:TITLE|SOURCE|42;Salvar as gravuras|32;Construir a barragem    g:time:TITLE|years ago;label|...    g:earth:TITLE|label;age|..."""

    def __init__(s, v, bg):
        _, s.kind, r = v.split(":", 2); s.a = r.split("|"); s.bg = backdrop(bg)

    def frame(s, u, t):
        im = Image.fromarray(s.bg.copy()); d = ImageDraw.Draw(im, "RGBA"); o = out3(t / .6); a = int(255 * o)
        d.rectangle((130, 118, 130 + 90 * o, 126), fill=RED + (a,)); d.text((128, 138), s.a[0], font=font("title", 76, 700), fill=WHITE + (a,)); getattr(s, s.kind)(d, t); return np.asarray(im)

    def bars(s, d, t):
        d.text((130, 246), s.a[1], font=font("text", 34, 500), fill=(190, 200, 204, 255)); n = 0
        for x in s.a[2:]:
            v, l = x.split(";"); o = out3((t - .7 - n * .9) / 1.4); y = 380 + n * 250; w = 1560 * float(v) / 50 * o; c = GOLD if n == 0 else (110, 146, 160)
            d.text((130, y - 4), l, font=font("text", 46, 700), fill=WHITE + (int(255 * min(1, o * 3)),)); d.rounded_rectangle((130, y + 66, 1690, y + 166), 8, fill=(255, 255, 255, 22))
            if o > 0:
                d.rounded_rectangle((130, y + 66, 130 + max(20, w), y + 166), 8, fill=c + (255,)); d.text((130 + w - 40, y + 116), f"{round(float(v) * o)}%", font=font("text", 74, 900), fill=INK + (255,), anchor="rm")
            n += 1

    def time(s, d, t):
        pts = [x.split(";") for x in s.a[1:]]; mx = max(float(p[0]) for p in pts); X = lambda v: 200 + 1500 * (1 - float(v) / mx); y = 640; g = ease((t - .5) / 4.2); d.rectangle((200, y - 5, 1700, y + 5), fill=(255, 255, 255, 50)); d.rectangle((200, y - 5, 200 + 1500 * g, y + 5), fill=GOLD + (255,))
        for i, (v, l, *q) in enumerate(pts):
            x = X(v); o = out3((200 + 1500 * g - x + 10) / 90) if g > 0 else 0; a = int(255 * o); up = i % 2 == 0; L = 150 if up else 130
            if o <= 0:
                continue
            d.line((x, y, x, y - L * o if up else y + L * o), fill=GOLD + (a,), width=4); d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=RED + (a,), outline=WHITE + (a,), width=4)
            an = "la" if i == 0 else "ra" if x > 1450 else "ma"; Y = y - L - 128 if up else y + L + 8; d.text((x, Y), q[0] if q else "", font=font("text", 56, 900), fill=GOLD + (a,), anchor=an); d.text((x, Y + 66), l, font=font("text", 38, 600), fill=WHITE + (a,), anchor=an)

    def anos(s, d, t):
        """sentences in years, limit of 25 marked"""
        n = 0; X = lambda v: 130 + 1500 * v / 25; o = out3((t - .4) / .6); d.line((X(25), 270, X(25), 1000), fill=RED + (int(255 * o),), width=6); d.text((X(25) - 16, 262), "máximo: 25 anos", font=font("text", 36, 700), fill=(255, 120, 104, int(255 * o)), anchor="rs")
        for x in s.a[1:]:
            v, l = x.split(";"); v = float(v); o = out3((t - .7 - n * 1.5) / 1.2); y = 300 + n * 172
            if o > 0:
                d.text((130, y - 4), l, font=font("text", 40, 700), fill=WHITE + (int(255 * min(1, o * 3)),)); d.rounded_rectangle((130, y + 54, X(max(1, v * o)), y + 134), 8, fill=GOLD + (255,)); d.text((X(max(4.6, v * o)) - 24, y + 94), f"{v:g} anos".replace(".", ","), font=font("text", 54, 900), fill=INK + (255,), anchor="rm")
            n += 1

    def acoes(s, d, t):
        """amounts against a goal, the last row: number;label"""
        q = [x.split(";") for x in s.a[1:]]; top = float(q[-1][0])
        for n, (v, l) in enumerate(q):
            v = float(v); o = out3((t - .5 - n * .9) / 1.1); y = 290 + n * 178; last = n == len(q) - 1
            if o > 0:
                d.text((130, y), l, font=font("text", 42, 700), fill=WHITE + (int(255 * min(1, o * 3)),)); e = 130 + 1580 * v / top * o; d.rounded_rectangle((130, y + 60, 1710, y + 142), 8, fill=(255, 255, 255, 22)); d.rounded_rectangle((130, y + 60, max(150, e), y + 142), 8, fill=(RED if last else GOLD) + (255,))
                w = f"{round(v * o):,}".replace(",", " "); d.text((e - 26, y + 101) if last else (e + 24, y + 101), w, font=font("text", 58, 900), fill=WHITE + (255,), anchor="rm" if last else "lm")

    def notas(s, d, t):
        """two drawn notes with the same number (an illustration, not a copy of a real note): number|left label|right label"""
        k, (g, l, r) = out3((t - .5) / .5), s.a[1:4]
        d.text((1830, 1010), "Ilustração, não é uma nota real", font=font("text", 26, 500), fill=(190, 200, 204, 255), anchor="ra")
        for n, (x, tx) in enumerate(((90, l), (990, r))):
            y = 330; w, h = 840, 470; d.rounded_rectangle((x + 10, y + 16, x + w + 10, y + h + 16), 12, fill=(0, 0, 0, 120)); d.rounded_rectangle((x, y, x + w, y + h), 12, fill=(222, 208, 172, 255)); d.rounded_rectangle((x + 20, y + 20, x + w - 20, y + h - 20), 8, outline=(96, 74, 52, 255), width=5); d.rounded_rectangle((x + 32, y + 32, x + w - 32, y + h - 32), 6, outline=(150, 122, 84, 255), width=2)
            for i in range(26):                               # engraved waves
                Y = y + 60 + i * 14; d.line([(X_, Y + 7 * math.sin(X_ / 34 + i * .7)) for X_ in range(x + 44, x + w - 44, 6)], fill=(170, 140, 96, 110), width=2)
            cx, cy = x + 190, y + 235; d.ellipse((cx - 118, cy - 140, cx + 118, cy + 140), fill=(206, 188, 148, 255), outline=(96, 74, 52, 255), width=5); K = (92, 70, 50, 255)
            d.polygon([(cx - 76, cy + 40), (cx + 76, cy + 40), (cx + 48, cy + 82), (cx - 48, cy + 82)], fill=K); d.line((cx, cy + 40, cx, cy - 100), fill=K, width=7); d.polygon([(cx - 58, cy - 72), (cx + 58, cy - 72), (cx + 70, cy + 22), (cx - 70, cy + 22)], fill=(236, 224, 192, 255), outline=K)      # a ship under sail
            d.line((cx, cy - 66, cx, cy + 16), fill=(178, 50, 40, 255), width=9); d.line((cx - 44, cy - 26, cx + 44, cy - 26), fill=(178, 50, 40, 255), width=9)
            d.text((x + 560, y + 88), "500", font=font("title", 150, 800), fill=K, anchor="ma"); d.text((x + 560, y + 262), "ESCUDOS", font=font("text", 46, 800), fill=K, anchor="ma")
            d.text((x + 560, y + 346), g, font=font("text", 62, 900), fill=(150, 26, 24, 255), anchor="ma")
            if k > 0:
                q = 1.5 - .5 * k; d.rounded_rectangle((x + 560 - 215 * q, y + 384 - 50 * q, x + 560 + 215 * q, y + 384 + 50 * q), 46, outline=RED + (int(255 * k),), width=10)
            d.text((x + w / 2, y + h + 44), tx, font=font("text", 44, 700), fill=(GOLD if n else WHITE) + (255,), anchor="ma")

    def dias(s, d, t):
        """days of the hunt from left to right: day;date;place"""
        X = lambda v: 190 + 1540 * (v - 1) / 28; y = 610; g = ease((t - .4) / 4); e = 190 + 1540 * g; d.rectangle((190, y - 5, 1730, y + 5), fill=(255, 255, 255, 50)); d.rectangle((190, y - 5, e, y + 5), fill=RED + (255,))
        for v in range(1, 30):
            d.line((X(v), y - 14, X(v), y + 14), fill=(255, 255, 255, 90), width=2)
        for i, q in enumerate(s.a[1:]):
            v, w, l = q.split(";"); x = X(float(v)); o = out3((e - x + 10) / 80); a = int(255 * o)
            if o <= 0:
                continue
            up = i % 2 == 0; Y = y - 270 if up else y + 150; d.line((x, y, x, y - 140 * o if up else y + 140 * o), fill=GOLD + (a,), width=4); d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=RED + (a,), outline=WHITE + (a,), width=4)
            an = "la" if x < 300 else "ra" if x > 1600 else "ma"; d.text((x, Y), w, font=font("text", 60, 900), fill=GOLD + (a,), anchor=an); d.text((x, Y + 70), l, font=font("text", 38, 600), fill=WHITE + (a,), anchor=an)

    def rota(s, d, t):
        """route between places on a close map: lat;lon;place;date"""
        pts = [q.split(";") for q in s.a[1:]]; la, lo = [float(p[0]) for p in pts], [float(p[1]) for p in pts]; k = min(620 / (max(la) - min(la) + .12), 1100 / ((max(lo) - min(lo) + .2) * .757)); cy, cx = (max(la) + min(la)) / 2, (max(lo) + min(lo)) / 2
        P = [(W / 2 - 60 + (b - cx) * .757 * k, 600 - (a - cy) * k) for a, b in zip(la, lo)]
        for i in range(1, len(P)):
            o = ease((t - .5 - i * 1.1) / 1); (x0, y0), (x1, y1) = P[i - 1], P[i]; n = int(26 * o)
            for q in range(n):
                if q % 2 == 0:
                    d.line((x0 + (x1 - x0) * q / 26, y0 + (y1 - y0) * q / 26, x0 + (x1 - x0) * (q + 1) / 26, y0 + (y1 - y0) * (q + 1) / 26), fill=(255, 96, 76, 255), width=8)
        for i, ((x, y), p) in enumerate(zip(P, pts)):
            o = out3((t - .5 - i * 1.1) / .5); a = int(255 * o)
            if o > 0:
                d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=RED + (a,), outline=WHITE + (a,), width=5); r = x < W / 2 and i % 2 == 1 and i != len(P) - 1; Y = y + 26 if i % 2 else y - 116; Y = y + 30 if i == 0 else Y; d.text((x, Y), p[2], font=font("text", 46, 800), fill=WHITE + (a,), anchor="ma", stroke_width=4, stroke_fill=INK + (a,)); d.text((x, Y + 50), p[3], font=font("text", 36, 700), fill=GOLD + (a,), anchor="ma", stroke_width=3, stroke_fill=INK + (a,))

    def earth(s, d, t):
        cols = [(126, 98, 66), (150, 116, 78), (104, 84, 62), (134, 106, 80), (92, 74, 58)]; rows = s.a[1:-1]; n = len(rows); y0, y1 = 270, 960; h = (y1 - y0 - 170) / n
        d.polygon([(130, y0), (560, y0 - 20), (640, y1), (130, y1)], fill=(84, 92, 100, 255))
        for i in range(n):                                    # the lowest layer falls first
            j = n - 1 - i; o = out3((t - .6 - i * .8) / .7); Y = y0 + j * h - 60 * (1 - o)
            if o > 0:
                a = int(235 * o); l, *q = rows[j].split(";"); d.rectangle((130, Y, 1050, Y + h - 5), fill=cols[j % 5] + (a,))
                for k in range(26):
                    x = 150 + (k * 197 + j * 91) % 880; yy = Y + 12 + (k * 53 + j * 37) % max(1, int(h - 34)); d.ellipse((x, yy, x + 10 + k % 9, yy + 7 + k % 5), fill=(60, 48, 38, int(a * .45)))
                d.line((1060, Y + h / 2, 1130, Y + h / 2), fill=WHITE + (a,), width=4); d.text((1150, Y + h / 2), q[0] if q else "", font=font("text", 58, 900), fill=GOLD + (a,), anchor="ls"); d.text((1150, Y + h / 2 + 14), l, font=font("text", 36, 600), fill=WHITE + (a,), anchor="la")
        P = np.float32([(170, 560), (200, 520), (262, 500), (330, 512), (392, 498), (430, 452), (462, 398), (478, 372), (490, 392), (520, 430), (556, 466), (560, 486), (532, 494), (500, 480), (478, 520), (466, 580), (452, 620), (450, 690), (456, 760), (438, 762), (428, 690), (416, 632), (340, 640), (262, 626), (240, 660), (226, 700), (232, 762), (214, 764), (202, 696), (196, 640), (178, 600)])
        q = np.concatenate([P[-1:], P, P[:2]]); w = np.linspace(0, 1, 9)[:-1, None]; C = [tuple(z) for i in range(1, len(q) - 2) for z in .5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * w + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * w ** 2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * w ** 3) + np.float32([10, 70])]
        g = ease(t / 1.6); C = C[:max(2, int(len(C) * g))] + ([C[0]] if g >= 1 else []); d.line(C, fill=(250, 214, 120, 235), width=8, joint="curve")
        o = out3((t - 1 - n * .8) / .8); a = int(255 * o)
        if o > 0:
            l, *q = s.a[-1].split(";"); d.line((660, 830, 1130, 830), fill=RED + (a,), width=6); d.text((1150, 838), q[0], font=font("text", 66, 900), fill=(255, 112, 92, a), anchor="ls"); d.text((1150, 850), l, font=font("text", 36, 600), fill=WHITE + (a,), anchor="la")


class Words:
    """big words bottom left: [start, end, BIG, small]; numbers count up"""

    def __init__(s, a, b, big, small):
        s.a, s.b = a, b; m = re.findall("[0-9]+", big); s.L = {}; s.big, s.small = big, small; s.n = int(m[0]) if len(m) == 1 and "," not in big and not (len(m[0]) == 4 and 1000 < int(m[0]) < 2100) else None

    def text(s, o):
        if s.n is None or o >= 1:
            return s.big
        v = f"{round(s.n * o):,}".replace(",", " "); i = [k for k, c in enumerate(s.big) if c in "0123456789"]; return s.big[:i[0]] + (v if len(str(s.n)) > 3 else v.replace(" ", "")) + s.big[i[-1] + 1:]

    def layer(s, tx):
        if tx not in s.L:
            im = Image.new("RGBA", (1500, 330), (0, 0, 0, 0)); z = 150
            while ImageDraw.Draw(im).textlength(s.big, font=font("text", z, 900)) > 1380:
                z -= 6
            sh = Image.new("L", (1500, 330), 0); e = ImageDraw.Draw(sh); f = font("text", z, 900); g = font("text", 46, 700); y = 200 - z
            for q, b in ((tx, 0), (s.small, 1)):
                e.text((44, 212 if b else y), q, font=g if b else f, fill=235, stroke_width=10)
            im = Image.merge("RGBA", (*[Image.new("L", im.size, 0)] * 3, sh.resize((375, 82)).resize(im.size, Image.BICUBIC))); a = np.asarray(im)[..., 3]; a = cv2.GaussianBlur(a, (0, 0), 9); im = Image.fromarray(np.dstack([np.zeros_like(a)] * 3 + [a])); d = ImageDraw.Draw(im)
            d.rectangle((4, y + z * .22, 14, 268), fill=RED + (255,)); d.text((44, y), tx, font=f, fill=GOLD + (255,), stroke_width=4, stroke_fill=INK + (255,)); d.text((44, 212), s.small, font=g, fill=WHITE + (255,), stroke_width=3, stroke_fill=INK + (255,)); s.L[tx] = np.asarray(im).astype(np.float32)
        return s.L[tx]

    def put(s, fr, t):
        if not s.a < t < s.b:
            return
        q = t - s.a; o = min(out3(q / .35), ease((s.b - t) / .35)); L = s.layer(s.text(round(out3(q / .9) * 14) / 14)); x = int(96 - 50 * (1 - out3(q / .45))); y = H - 420; r = fr[y:y + 330, x:x + 1500]; k = L[..., 3:] / 255 * o; r[:] = (r * (1 - k) + L[..., :3] * k).astype(np.uint8)
