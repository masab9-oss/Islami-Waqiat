"""Builds one Portugal Adormecido documentary: python build.py NAME   (needs voice/NAME.json, plan/NAME.json)
plan = {"shots": [[visual, ...] for every paragraph]}; visual = "c:SET:N" (photo N of probe/SET.json, credited on screen),
"a:KEY" (AI picture, prompt in plan["ai"], marked on screen), "p:QUERY" or "p:QUERY#N" (Pixabay clip), "m:LAT,LON,LABEL" (map)."""
import base64, io, json, math, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from voice import script, D
W, H, FPS, FADE = 1920, 1080, 25, 0.7
NAME = sys.argv[1]; PLAN = json.load(open(f"{D}/plan/{NAME}.json")); VO = json.load(open(f"{D}/voice/{NAME}.json")); SC = script(NAME)
A = f"{D}/assets/{NAME}"; O = f"{D}/out"; os.makedirs(A, exist_ok=True); os.makedirs(O, exist_ok=True)
UA = {"User-Agent": "DocumentaryBuilder/1.0 (GitHub Actions)"}
PROBE = {}
log = lambda *a: print(*a, flush=True)


def get(u, head=UA, data=None, t=120):
    for i in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=head, data=data), timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == 5:
                raise
            time.sleep(min(70, 8 * 2 ** i))
        except OSError:
            if i == 5:
                raise
            time.sleep(8)


def font(n, s, w=600):
    f = ImageFont.truetype(f"{D}/brand/{n}.ttf", s); f.set_variation_by_axes([w]); return f


def photo(v):
    s, n = v[2:].split(":")
    PROBE.setdefault(s, json.load(open(f"{D}/probe/{s}.json")))
    x = PROBE[s][int(n)]; p = f"{A}/{s}_{n}.jpg"
    if not os.path.exists(p):
        im = Image.open(io.BytesIO(get(x["url"]))).convert("RGB"); im.thumbnail((2400, 2400)); im.save(p, quality=92); time.sleep(1)
    by = re.sub(r"\s+", " ", x["by"])[:42] or "autor desconhecido"
    return p, f"Foto: {by} · Wikimedia Commons · {x['lic']}", x


def ai(v):
    k = v[2:]; p = f"{A}/ai_{k}.jpg"
    if not os.path.exists(p):
        body = {"model": "agnes-image-2.5-flash", "size": "1K", "ratio": "16:9", "return_base64": True, "prompt": PLAN["ai_style"] + PLAN["ai"][k]}
        d = json.loads(get("https://apihub.agnes-ai.com/v1/images/generations", {"Authorization": "Bearer " + os.environ["AGNES_KEY"].strip(),
                       "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"}, json.dumps(body).encode(), 300))["data"][0]
        raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else get(d["url"])
        Image.open(io.BytesIO(raw)).convert("RGB").save(p, quality=93); log("ai", k); time.sleep(6)
    return p, "Reconstituição criada com IA"


def clip(v, sec):
    q, _, n = v[2:].partition("#"); p = f"{A}/clip_{re.sub('[^a-z0-9]', '_', v[2:].lower())}.mp4"
    if not os.path.exists(p):
        h = json.loads(get("https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": os.environ["PIXABAY_KEY"].strip(), "q": q, "safesearch": "true", "per_page": 20})))["hits"]
        h = [x for x in h if x["duration"] >= 8][int(n or 0)]; u = h["videos"]["large"]["url"] or h["videos"]["medium"]["url"]
        open(p, "wb").write(get(u, t=300)); log("clip", v, h["pageURL"])
    return p, ""


def cover(im, w, h):
    r = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS)
    x, y = (im.width - w) // 2, int((im.height - h) * .42); return im.crop((x, y, x + w, y + h))


def still(path):
    """whole picture a little larger than the frame; tall pictures sit on a blurred copy of themselves"""
    im = Image.open(path).convert("RGB"); w, h = int(W * 1.15), int(H * 1.15)
    if im.width / im.height >= 1.25:
        return np.asarray(cover(im, w, h))
    bg = np.asarray(cover(im.resize((im.width // 4, im.height // 4)), w // 4, h // 4)); bg = cv2.GaussianBlur(bg, (0, 0), 14)
    bg = Image.fromarray((cv2.resize(bg, (w, h)) * .42).astype(np.uint8)); im = im.resize((int(im.width * h * .9 / im.height), int(h * .9)), Image.LANCZOS)
    if im.width > w:
        im = im.resize((w, im.height * w // im.width), Image.LANCZOS)
    bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); return np.asarray(bg)


def mapimg(v):
    la, lo, label = v[2:].split(",", 2); la, lo = float(la), float(lo); g = json.load(open(D + "/brand/map.json"))
    w, h = int(W * 1.15), int(H * 1.15); S = 2; k = h * S / 6.4; cx, cy = -8.0 + 1.7, 39.55
    xy = lambda x, y: ((x - cx) * math.cos(math.radians(39.6)) * k + w * S / 2, (cy - y) * k + h * S / 2)
    im = Image.new("RGB", (w * S, h * S), (24, 44, 54)); d = ImageDraw.Draw(im)
    for c, col in (("Morocco", (52, 62, 58)), ("France", (52, 62, 58)), ("Spain", (62, 72, 66)), ("Portugal", (196, 168, 112))):
        for p in g[c]:
            d.polygon([xy(*q) for q in p], fill=col, outline=(20, 32, 38), width=5)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im); x, y = (t / S for t in xy(lo, la))
    for r, c in ((30, (150, 44, 36)), (20, (255, 246, 226)), (12, (176, 40, 32))):
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    f = font("title", 64, 700); tw = d.textlength(label, font=f)
    d.text((x + 48, y - 46), label, font=f, fill=(255, 246, 226), stroke_width=5, stroke_fill=(24, 34, 40))
    d.text((xy(-9.0, 39.4)[0] / S - 620, h * .5), "PORTUGAL", font=font("title", 76, 500), fill=(120, 146, 152))
    d.text((xy(-5.6, 39.6)[0] / S, h * .55), "ESPANHA", font=font("title", 60, 500), fill=(104, 118, 112)); return np.asarray(im)


def layer(draw):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), im); a = np.asarray(im).astype(np.float32)
    ys, xs = np.where(a[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return a[y0:y1, x0:x1, :3], a[y0:y1, x0:x1, 3:] / 255, (y0, y1, x0, x1)


def put(fr, L, o):
    c, a, (y0, y1, x0, x1) = L; r = fr[y0:y1, x0:x1]; k = a * o; r[:] = (r * (1 - k) + c * k).astype(np.uint8)


def credit(t):
    def dr(d, im):
        f = font("text", 25, 500); w = d.textlength(t, font=f); d.rounded_rectangle((W - w - 58, H - 58, W - 26, H - 20), 8, fill=(0, 0, 0, 105)); d.text((W - w - 42, H - 55), t, font=f, fill=(255, 255, 255, 225))
    return layer(dr)


def chapter(n, t):
    def dr(d, im):
        for y in range(H - 420, H):
            d.line((0, y, W, y), fill=(0, 0, 0, int(190 * (y - H + 420) / 420)))
        d.rectangle((110, H - 262, 118, H - 128), fill=(214, 176, 98, 255)); d.text((146, H - 272), f"CAPÍTULO {n}", font=font("text", 34, 700), fill=(226, 192, 120, 255))
        s = 84
        while d.textlength(t, font=font("title", s, 700)) > W - 300:
            s -= 4
        d.text((144, H - 236), t, font=font("title", s, 700), fill="white")
    return layer(dr)


def logo():
    def dr(d, im):
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, 120))
        for t, s, y, c, w in (("PORTUGAL", 62, 400, (226, 192, 120, 255), 500), ("Adormecido", 150, 465, (255, 255, 255, 255), 700)):
            f = font("title", s, w); d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c)
    return layer(dr)


# ---- timing: where each paragraph starts in the joined voice
GAP = 0.9; par, t0 = [], 0.6; files = []
for r in VO:
    files.append((r["file"], t0)); par += [t0 + s for s in r["starts"]]; t0 += r["sec"] + GAP
TOTAL = t0 + 3.5
assert len(par) == len(SC) == len(PLAN["shots"]), (len(par), len(SC), len(PLAN["shots"]))
par[0] = 0; ends = [max(0, p - .25) for p in par[1:]] + [TOTAL]; par = [0] + [max(0, p - .25) for p in par[1:]]
shots, credits, marks, n = [], [], [(0, "Introdução")], 0
for i, vs in enumerate(PLAN["shots"]):
    if SC[i][1]:
        n += 1; marks.append((par[i], SC[i][1]))
    for j, v in enumerate(vs):
        a = par[i] + (ends[i] - par[i]) * j / len(vs); b = par[i] + (ends[i] - par[i]) * (j + 1) / len(vs)
        shots.append({"v": v, "a": a, "b": b, "chap": (n, SC[i][1]) if SC[i][1] and j == 0 else None, "par": i})
for s in shots:
    v = s["v"]; s["cr"] = None
    if v[0] == "c":
        p, t, x = photo(v); s["img"] = p; s["cr"] = t; c = f"{x['title']} - {x['by'] or 'autor desconhecido'}, {x['lic']}, {x['page']}"
        credits += [c] if c not in credits else []
    elif v[0] == "a":
        s["img"], s["cr"] = ai(v)
    elif v[0] == "p":
        s["clip"], _ = clip(v, s["b"] - s["a"])
json.dump({"total": TOTAL, "chapters": marks, "credits": credits}, open(f"{O}/{NAME}_info.json", "w"), ensure_ascii=False, indent=1)
long = [(round(s["b"] - s["a"], 1), s["v"]) for s in shots if s["b"] - s["a"] > 12]
log("total", round(TOTAL), "s, shots", len(shots), "longer than 12 s:", long)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - .34 * np.clip((((xx / W - .5) / .5) ** 2 + ((yy / H - .5) / .5) ** 2) / 2, 0, 1) ** 1.3)
VIG8 = np.repeat((VIG * 255).astype(np.uint8)[..., None], 3, 2)


class Shot:
    def __init__(s, d, k):
        s.d, s.k = d, k; s.L = credit(d["cr"]) if d["cr"] else None; s.C = chapter(*d["chap"]) if d["chap"] else None; s.cap = None
        s.im = mapimg(d["v"]) if d["v"][0] == "m" else still(d["img"]) if "img" in d else None
        if s.im is None:
            s.cap = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", d["clip"], "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                                      "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)

    def frame(s, t):
        a, b = s.d["a"] - FADE / 2, s.d["b"] + FADE / 2; u = min(1, max(0, (t - a) / (b - a)))
        if s.cap:
            f = np.frombuffer(s.cap.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3)
        else:
            h, w = s.im.shape[:2]; z0, z1 = ((1.0, 1.13), (1.13, 1.0), (1.09, 1.09), (1.09, 1.09))[s.k % 4]; z = z0 + (z1 - z0) * u; q = W * z / w
            q = max(q, W / w, H / h); mx, my = w * q - W, h * q - H; fx = (.5, .5, u, 1 - u)[s.k % 4]
            f = cv2.warpAffine(s.im, np.float32([[q, 0, -mx * fx], [0, q, -my * .45]]), (W, H), flags=cv2.INTER_LINEAR)
        f = cv2.multiply(f, VIG8, scale=1 / 255)
        if s.L:
            put(f, s.L, min(1, max(0, (t - s.d["a"]) / .6)))
        if s.C:
            q = t - s.d["a"]; o = min(1, max(0, (q - .3) / .7)) * min(1, max(0, (5.2 - q) / .7))
            if o > 0:
                put(f, s.C, o)
        return f


hook = next(i for i, x in enumerate(SC) if x[1]) - 1; LOGO = logo(); lt = par[hook]        # "Esta é a história de ..."
raw = f"{O}/{NAME}_v.mp4"
if "--stills" not in sys.argv:
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                            "-pix_fmt", "yuv420p", "-color_range", "tv", raw], stdin=subprocess.PIPE)
    cur, k, nxt = Shot(shots[0], 0), 0, None
    for i in range(int(TOTAL * FPS)):
        t = i / FPS
        if k + 1 < len(shots) and t >= shots[k]["b"] - FADE / 2:
            nxt = nxt or Shot(shots[k + 1], k + 1); o = (t - shots[k]["b"] + FADE / 2) / FADE
            f = nxt.frame(t) if o >= 1 else cv2.addWeighted(cur.frame(t), 1 - o, nxt.frame(t), o, 0)
            if o >= 1:
                if cur.cap:
                    cur.cap.kill()
                cur, nxt, k = nxt, None, k + 1
        else:
            f = cur.frame(t)
        if lt < t < lt + 4:
            put(f, LOGO, min(1, (t - lt) / .8) * min(1, (lt + 4 - t) / .8))
        if t > TOTAL - 1.5:
            f = (f * max(0, (TOTAL - t) / 1.5)).astype(np.uint8)
        enc.stdin.write(f.tobytes())
        if i % 2500 == 0:
            log("frame", i, "of", int(TOTAL * FPS))
    enc.stdin.close(); assert enc.wait() == 0
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", raw]; fl = ""
    for n_, (f_, at) in enumerate(files):
        cmd += ["-i", f"{D}/voice/{f_}"]; fl += f"[{n_ + 1}:a]aresample=48000,adelay={int(at * 1000)}:all=1[v{n_}];"
    fl += "".join(f"[v{i}]" for i in range(len(files))) + f"amix={len(files)}:normalize=0,highpass=70,loudnorm=I=-15:TP=-1.5:LRA=9,apad,atrim=0:{TOTAL}[vo];"
    fl += f"anoisesrc=color=brown:r=48000:d={TOTAL}:a=0.5,lowpass=520,tremolo=f=0.11:d=0.5,volume=-31dB,afade=t=in:d=3,afade=t=out:st={TOTAL - 3}:d=3[w];[vo][w]amix=2:normalize=0:duration=first[a]"
    subprocess.run(cmd + ["-filter_complex", fl, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", f"{O}/{NAME}.mp4"], check=True); os.remove(raw)
# ---- check sheet: middle of every shot, with the paragraph number
S = Image.new("RGB", (6 * 320, math.ceil(len(shots) / 6) * 206), "white"); d = ImageDraw.Draw(S)
for i, s in enumerate(shots):
    if "--stills" in sys.argv:
        o = Shot(s, i); fr = o.frame((s["a"] + s["b"]) / 2)
        if o.cap:
            o.cap.kill()
        im = Image.fromarray(fr)
    else:
        im = Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(s['a'] + s['b']) / 2:.2f}", "-i", f"{O}/{NAME}.mp4", "-frames:v", "1", "-f", "image2pipe", "-c:v", "mjpeg", "-"], capture_output=True).stdout))
    x, y = i % 6 * 320, i // 6 * 206; S.paste(im.resize((318, 179)), (x, y)); d.text((x + 3, y + 181), f"{i} p{s['par']} {s['a']:.0f}s {s['v'][:26]}", font=font("text", 19), fill="black")
S.save(f"{O}/{NAME}_sheet.jpg", quality=82); log("done")
