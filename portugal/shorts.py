"""Shorts (1080x1920) cut from the pictures of a long video: python shorts.py FROM   -> out/KEY.mp4 for every short of that video, + sheet."""
import difflib, glob, json, math, os, re, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from voice import D, V, hear, norm, script
W, H, FPS, PH = 1080, 1920, 30, 1330                          # PH = height of the clear picture; the rest is a dark blurred copy
TOP = 270; SRC = sys.argv[1]; O = D + "/out"; os.makedirs(O, exist_ok=True)
CFG = {k: x for k, x in json.load(open(D + "/shorts.json")).items() if x["from"] == SRC}; SET = "shorts_" + SRC if os.path.exists(f"{D}/s/shorts_{SRC}.txt") else "shorts"; SC = script(SET); VO = json.load(open(f"{V}/{SET}.json"))[0]


def font(n, s, w):
    f = ImageFont.truetype(f"{D}/brand/{n}.ttf", s); f.set_variation_by_axes([w]); return f


def words(text, wav):
    """start and end of every script word, from what Whisper hears"""
    at, heard = [], ""
    for w, a, b in hear(wav):
        n = norm(w); heard += n; at += [a + (b - a) * k / max(1, len(n)) for k in range(len(n))]
    ws = text.split(); full = "".join(map(norm, ws)); hit = {}
    for i, j, n in difflib.SequenceMatcher(None, full, heard, autojunk=False).get_matching_blocks():
        hit.update({i + k: j + k for k in range(n)})
    out, pos, last = [], 0, 0.0
    for w in ws:
        h = [p for p in range(pos, pos + len(norm(w))) if p in hit]; t = at[hit[h[0]]] if h else None
        out.append([w, t]); pos += len(norm(w))
    for i, x in enumerate(out):                               # words not heard: between their neighbours
        if x[1] is None:
            nx = next((y[1] for y in out[i + 1:] if y[1] is not None), last + .3); x[1] = last + (nx - last) / 2
        x[1] = max(x[1], last); last = x[1]
    return out


def base(name):
    p = f"{D}/assets/{SRC}/{name}.jpg"; im = Image.open(p).convert("RGB"); r = (PH * 1.12) / im.height
    if im.width * r < W * 1.12:
        r = W * 1.12 / im.width
    big = np.asarray(im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS))
    q = max(W / 8 / im.width, H / 8 / im.height); s = im.resize((math.ceil(im.width * q), math.ceil(im.height * q)))
    x, y = (s.width - W // 8) // 2, (s.height - H // 8) // 2
    bg = cv2.GaussianBlur(np.asarray(s.crop((x, y, x + W // 8, y + H // 8))), (0, 0), 6); bg = (cv2.resize(bg, (W, H)) * .34).astype(np.uint8); return big, bg


def credit(name):
    if name.startswith("ai_"):
        return "Reconstituição criada com IA"
    s, n = name.rsplit("_", 1); x = json.load(open(f"{D}/probe/{s}.json"))[int(n)]; return f"Foto: {re.sub(r'\s+', ' ', x['by'])[:36] or 'autor desconhecido'} · Commons · {x['lic']}"


EDGE = np.ones(PH, np.float32); EDGE[:90] = np.linspace(0, 1, 90); EDGE[-90:] = np.linspace(1, 0, 90); EDGE = (EDGE[:, None, None] * 255).astype(np.uint8).repeat(W, 1).repeat(3, 2); INV = 255 - EDGE


def text(lines, size, y, col, stroke, fnt="text", wt=900, maxw=980):
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(fnt, size, wt)
    while max(d.textlength(t, font=f) for t in lines) > maxw:
        size -= 2; f = font(fnt, size, wt)
    for i, t in enumerate(lines):
        d.text((W / 2, 20 + i * size * 1.14), t, font=f, fill=col, anchor="ma", stroke_width=stroke, stroke_fill=(8, 14, 20))
    a = np.asarray(im)[:H - y]; r = np.where(a[..., 3].any(1))[0]; return a[r[0]:r[-1] + 1], y + int(r[0])


def put(fr, L, o=1.0):
    a, y = L; k = (a[..., 3:].astype(np.float32) / 255 * o); r = fr[y:y + a.shape[0]]; r[:] = (r * (1 - k) + a[..., :3] * k).astype(np.uint8)


sheet = []
for key, x in CFG.items():
    i = x["par"]; a = max(0, VO["starts"][i] - .08); b = VO["starts"][i + 1] - .12 if i + 1 < len(VO["starts"]) else VO["sec"]
    wav = f"{O}/{key}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f"{V}/{VO['file']}", "-af", "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000", wav], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav], capture_output=True, text=True).stdout) + .7
    ws = words(SC[i][2], wav); sent = [0.0] + [ws[n + 1][1] for n in range(len(ws) - 1) if ws[n][0][-1] in ".?!"]
    vis = x["v"]; assert len(vis) == len(sent), (key, len(vis), len(sent)); cuts = sent + [dur]
    groups, cur = [], []                                      # captions: up to 4 words, never across a sentence
    for n, (w, t) in enumerate(ws):
        cur.append((w, t))
        if len(cur) == 4 or w[-1] in ".?!," or n == len(ws) - 1:
            groups.append(cur); cur = []
    caps = [(g[0][1], groups[n + 1][0][1] if n + 1 < len(groups) else dur, text([" ".join(w for w, _ in g)], 92, 1290, (255, 255, 255, 255), 9)) for n, g in enumerate(groups)]
    hook = text(x["hook"].split("\n"), 78, 82 if "\n" in x["hook"] else 120, (255, 208, 84, 255), 8); logo = text(["Portugal Adormecido"], 50, 1580, (255, 255, 255, 235), 4, "title", 700)
    endc = text(["VÍDEO COMPLETO", "NO CANAL"], 112, 640, (255, 208, 84, 255), 9); ims = [base(v) for v in vis]; crs = [text([credit(v)], 27, 1510, (255, 255, 255, 210), 2, wt=500) for v in vis]
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
                            "-af", "apad", "-t", f"{dur:.2f}", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{O}/{key}.mp4"], stdin=subprocess.PIPE)

    def shot(n, t):
        big, bg = ims[n]; u = min(1, max(0, (t - cuts[n] + .2) / (cuts[n + 1] - cuts[n] + .4))); hh, ww = big.shape[:2]; z = (1.0, 1.07)[n % 2] + (.07 if n % 2 == 0 else -.07) * u
        q = z / 1.12 * 1.0; q = max(q, W / ww, PH / hh); fx = (.32 + .36 * u) if n % 2 == 0 else (.68 - .36 * u)
        p = cv2.warpAffine(big, np.float32([[q, 0, -(ww * q - W) * fx], [0, q, -(hh * q - PH) * .45]]), (W, PH), flags=cv2.INTER_LINEAR)
        f = bg.copy(); r = f[TOP:TOP + PH]; r[:] = cv2.add(cv2.multiply(p, EDGE, scale=1 / 255), cv2.multiply(r, INV, scale=1 / 255)); put(f, crs[n]); return f
    N = int(dur * FPS); pick = {int(N * k / 6 + N / 12) for k in range(6)}
    for k in range(N):
        t = k / FPS; n = max(m for m in range(len(vis)) if cuts[m] <= t); f = shot(n, t)
        if n and t - cuts[n] < .22:
            o = (t - cuts[n]) / .22; f = cv2.addWeighted(shot(n - 1, t), 1 - o, f, o, 0)
        put(f, hook); last = t >= cuts[-2]
        put(f, logo)
        if last:
            put(f, endc, min(1, (t - cuts[-2]) / .25))
        c = next((c for c in caps if c[0] <= t < c[1]), None)
        if c:
            put(f, c[2])
        enc.stdin.write(f.tobytes())
        if k in pick:
            sheet.append(Image.fromarray(f).resize((324, 576)))
    enc.stdin.close(); assert enc.wait() == 0; print(key, round(dur, 1), "s", [round(c, 1) for c in cuts], flush=True)
S = Image.new("RGB", (6 * 328, 580 * len(CFG)), "white")
for i, im in enumerate(sheet):
    S.paste(im, (i % 6 * 328, i // 6 * 580))
S.save(f"{O}/{SRC}_shorts_sheet.jpg", quality=85)
