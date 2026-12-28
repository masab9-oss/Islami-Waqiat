"""Builds one Veredicto Portugal documentary: python build.py NAME   (needs voice/NAME.json, plan/NAME.json)
plan = {"shots": [[visual, ...] for every paragraph]}; visual = "c:SET:N" (photo N of probe/SET.json, credited on screen),
"a:KEY" (AI picture, prompt in plan["ai"], marked on screen), "p:QUERY" or "p:QUERY#N" (Pixabay clip), "m:LAT,LON,LABEL" (map), "g:..." (graphic, see fx.py), "t:" (the thumbnail as a title card).
"@x,y" after a photo or AI picture = where the close second half looks. plan["txt"] = {paragraph: [[words of the text where it appears, BIG, small]]}, plan["amb"] = {paragraph: sound of the place}."""
import base64, io, json, math, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from voice import script, D
import fx, sound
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
    v = v.split("@")[0]; s, n = v[2:].split(":")
    PROBE.setdefault(s, json.load(open(f"{D}/probe/{s}.json")))
    x = PROBE[s][int(n)]; p = f"{A}/{s}_{n}.jpg"
    if not os.path.exists(p):
        im = Image.open(io.BytesIO(get(x["url"]))).convert("RGB"); im.thumbnail((2400, 2400)); im.save(p, quality=92); time.sleep(1)
    by = re.sub(r"\s+", " ", x["by"])[:42] or "autor desconhecido"
    pre = "Siega Verde, sítio irmão em Espanha · " if x["title"].startswith("Siega Verde") else ""
    return p, f"{pre}Foto: {by} · Wikimedia Commons · {x['lic']}", x


def ai(v):
    k = v[2:].split("@")[0]; p = f"{A}/ai_{k}.jpg"
    if not os.path.exists(p):
        body = {"model": "agnes-image-2.5-flash", "size": "1K", "ratio": "16:9", "return_base64": True, "prompt": (PLAN["ai_style2"] + PLAN["ai"][k][1:] if PLAN["ai"][k][0] == "!" else PLAN["ai_style"] + PLAN["ai"][k])}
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
    return p, "Imagem ilustrativa"


def cover(im, w, h, foc=(.5, .42)):
    r = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS)
    x, y = int((im.width - w) * foc[0]), int((im.height - h) * foc[1]); return im.crop((x, y, x + w, y + h))


def still(path, z=1.0, foc=(.5, .42)):
    """picture a little larger than the frame; z > 1 = closer, looking at foc; tall pictures first sit on a blurred copy of themselves"""
    im = Image.open(path).convert("RGB"); w, h = int(W * 1.15), int(H * 1.15)
    if im.width / im.height >= 1.25 or z > 1:
        if im.width / im.height >= 1.25 and z > 1:
            cw, ch = min(im.width, im.height * W / H) / z, min(im.height, im.width * H / W) / z; x, y = (im.width - cw) * foc[0], (im.height - ch) * foc[1]; im = im.crop((int(x), int(y), int(x + cw), int(y + ch)))
        return np.asarray(cover(im, w, h, foc)), True
    bg = np.asarray(cover(im.resize((im.width // 4, im.height // 4)), w // 4, h // 4)); bg = cv2.GaussianBlur(bg, (0, 0), 14)
    bg = Image.fromarray((cv2.resize(bg, (w, h)) * .42).astype(np.uint8)); im = im.resize((int(im.width * h * .9 / im.height), int(h * .9)), Image.LANCZOS)
    if im.width > w:
        im = im.resize((w, im.height * w // im.width), Image.LANCZOS)
    bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); return np.asarray(bg), False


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
        d.rectangle((110, H - 262, 118, H - 128), fill=(214, 176, 98, 255)); d.text((146, H - 272), f"CAPÍTULO {n}", font=font("text", 34, 700), fill=(226, 192, 120, 255), stroke_width=4, stroke_fill=(16, 22, 26, 255))
        s = 84
        while d.textlength(t, font=font("title", s, 700)) > W - 300:
            s -= 4
        d.text((144, H - 236), t, font=font("title", s, 700), fill="white")
    return layer(dr)


def logo():
    def dr(d, im):
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, 120))
        for t, s, y, c, w in (("VEREDICTO", 170, 400, (240, 228, 210, 255), 800), ("PORTUGAL", 84, 590, (214, 52, 52, 255), 600)):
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
        v, _, fo = v.partition("@") if v[0] in "ca" else (v, "", ""); fo = tuple(map(float, fo.split(","))) if fo else (.5, .45)
        parts = [(a, b, 1.0)] if b - a < 6.4 or v[0] not in "ca" else [(a, a + (b - a) * .55, 1.0), (a + (b - a) * .55, b, 1.42)]      # wide, then a cut closer
        for q, (a, b, z) in enumerate(parts):
            shots.append({"v": v, "a": a, "b": b, "z": z, "foc": fo, "cut": q > 0, "chap": (n, SC[i][1]) if SC[i][1] and j == q == 0 else None, "par": i})
words = []
for i, x in PLAN.get("txt", {}).items():
    i = int(i); tx = SC[i][2]; busy = par[i] + 5.4 if SC[i][1] else 0
    for w_, big, small in x:
        assert w_ in tx, (i, w_); at = max(busy, par[i] + .25 + (ends[i] - par[i] - 1) * tx.index(w_) / len(tx) - .15); words.append(fx.Words(at, at + 3.6, big, small)); busy = at + 3.7
for s in shots:
    v = s["v"]; s["cr"] = None
    if v[0] == "c":
        p, t, x = photo(v); s["img"] = p; s["cr"] = t; c = f"{x['title']} - {x['by'] or 'autor desconhecido'}, {x['lic']}, {x['page']}"
        credits += [c] if c not in credits else []
    elif v[0] == "a":
        s["img"], s["cr"] = ai(v)
    elif v[0] == "t":                                         # YouTube may offer it among its three thumbnails
        _, s["cr"] = ai(PLAN["thumb"]["v"]); subprocess.run([sys.executable, D + "/thumb.py", NAME], check=True); s["card"] = f"{O}/{NAME}_thumb.jpg"
    elif v[0] == "p":
        s["clip"], s["cr"] = clip(v, s["b"] - s["a"])
json.dump({"total": TOTAL, "chapters": marks, "credits": credits}, open(f"{O}/{NAME}_info.json", "w"), ensure_ascii=False, indent=1)
long = [(round(s["b"] - s["a"], 1), s["v"]) for s in shots if s["b"] - s["a"] > 12]
log("total", round(TOTAL), "s, shots", len(shots), "longer than 12 s:", long)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - .34 * np.clip((((xx / W - .5) / .5) ** 2 + ((yy / H - .5) / .5) ** 2) / 2, 0, 1) ** 1.3)
VIG8 = np.repeat((VIG * 255).astype(np.uint8)[..., None], 3, 2)


class Shot:
    def __init__(s, d, k):
        s.d, s.k = d, k; s.G = None; s.dep = None; s.L = credit(d["cr"]) if d["cr"] else None; s.C = chapter(*d["chap"]) if d["chap"] else None; s.cap = None
        if d["v"][0] == "m":
            s.G = fx.Map(d["v"])
        elif d["v"][0] == "g":
            b = next((x["img"] for x in reversed(shots[:shots.index(d)]) if "img" in x), None); s.G = fx.Graphic(d["v"], still(b)[0] if b else None)
        elif "card" in d:
            s.im = np.asarray(Image.open(d["card"]).convert("RGB").resize((W, H), Image.LANCZOS))
        elif "img" in d:
            s.im, full = still(d["img"], d["z"], d["foc"]); s.dep = fx.depth(s.im, A) if full else None
        else:
            s.cap = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", d["clip"], "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                                      "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)

    def frame(s, t):
        a, b = s.d["a"] - .3, s.d["b"] + .3; u = min(1, max(0, (t - a) / (b - a)))
        if s.G:
            f = s.G.frame(u, t - s.d["a"])
        elif "card" in s.d:
            z = 1 + .02 * u; f = cv2.warpAffine(s.im, np.float32([[z, 0, W * (1 - z) / 2], [0, z, H * (1 - z) / 2]]), (W, H), flags=cv2.INTER_LINEAR)
        elif s.cap:
            f = np.frombuffer(s.cap.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3)
        else:
            f = fx.camera(s.im, s.dep, s.k, u)
        f = f if "card" in s.d else cv2.multiply(f, VIG8, scale=1 / 255)
        if s.L:
            put(f, s.L, min(1, max(0, (t - s.d["a"]) / .6)))
        if s.C:
            q = t - s.d["a"]; o = min(1, max(0, (q - .3) / .7)) * min(1, max(0, (5.2 - q) / .7))
            if o > 0:
                put(f, s.C, o)
        return f


for w_ in words:                                              # nothing is written over a title card (YouTube may take it as the thumbnail)
    for s in shots:
        if "card" in s and w_.a < s["b"] and w_.b > s["a"]:
            if w_.a < s["a"] - 1:
                w_.b = s["a"] - .1
            else:
                w_.b += s["b"] + .1 - w_.a; w_.a = s["b"] + .1
            log("words moved off the card", w_.big, round(w_.a, 1), round(w_.b, 1))
hook = next(i for i, x in enumerate(SC) if x[1]) - 1; LOGO = logo(); lt = par[hook]        # "Esta é a história de ..."
raw = f"{O}/{NAME}_v.mp4"
if "--stills" not in sys.argv:
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                            "-pix_fmt", "yuv420p", "-color_range", "tv", raw], stdin=subprocess.PIPE)
    cur, k, nxt = Shot(shots[0], 0), 0, None
    for i in range(int(TOTAL * FPS)):
        t = i / FPS; FADE = .08 if k + 1 < len(shots) and (shots[k + 1]["cut"] or "card" in shots[k] or "card" in shots[k + 1]) else .3 if t < 20 else .6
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
        for w_ in words:
            w_.put(f, t)
        if t > TOTAL - 1.5:
            f = (f * max(0, (TOTAL - t) / 1.5)).astype(np.uint8)
        enc.stdin.write(f.tobytes())
        if i % 2500 == 0:
            log("frame", i, "of", int(TOTAL * FPS))
    enc.stdin.close(); assert enc.wait() == 0
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", raw]; fl = ""
    for n_, (f_, at) in enumerate(files):
        cmd += ["-i", f"{D}/voice/{f_}"]; fl += f"[{n_ + 1}:a]aresample=48000,adelay={int(at * 1000)}:all=1[v{n_}];"
    fl += "".join(f"[v{i}]" for i in range(len(files))) + f"amix={len(files)}:normalize=0,highpass=70,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{TOTAL},asplit[vo][sc];"
    amb = [(par[int(i)], ends[int(i)], k_) for i, k_ in PLAN.get("amb", {}).items()]
    hits = [(m_[0] + .3, "boom") for m_ in marks[1:]] + [(lt, "boom")] + [(m_[0] - .7, "whoosh") for m_ in marks[1:]] + [(w_.a, "tick") for w_ in words] + [(x["a"] - .5, "whoosh") for x in shots if x["v"][0] in "mg"]
    bw = f"{O}/{NAME}_bed.f32"; sound.bed(TOTAL, amb, hits).tofile(bw); cmd += ["-f", "f32le", "-ar", "48000", "-ac", "2", "-i", bw]
    fl += f"[{len(files) + 1}:a][sc]sidechaincompress=threshold=0.03:ratio=2.2:attack=60:release=700[w];[vo][w]amix=2:normalize=0:duration=first,alimiter=limit=0.85:level=0[a]"        # the bed goes down under the voice
    subprocess.run(cmd + ["-filter_complex", fl, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", f"{O}/{NAME}.mp4"], check=True); os.remove(raw); os.remove(bw)
# ---- check sheet: middle of every shot, with the paragraph number
S = Image.new("RGB", (6 * 320, math.ceil(len(shots) / 6) * 206), "white"); d = ImageDraw.Draw(S)
for i, s in enumerate(shots):
    if "--stills" in sys.argv:
        o = Shot(s, i); t = (s["a"] * .3 + s["b"] * .7); fr = o.frame(t).copy(); [w_.put(fr, t) for w_ in words]
        if o.cap:
            o.cap.kill()
        im = Image.fromarray(fr)
    else:
        im = Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(s['a'] + s['b']) / 2:.2f}", "-i", f"{O}/{NAME}.mp4", "-frames:v", "1", "-f", "image2pipe", "-c:v", "mjpeg", "-"], capture_output=True).stdout))
    x, y = i % 6 * 320, i // 6 * 206; S.paste(im.resize((318, 179)), (x, y)); d.text((x + 3, y + 181), f"{i} p{s['par']} {s['a']:.0f}s {s['v'][:26]}", font=font("text", 19), fill="black")
S.save(f"{O}/{NAME}_sheet.jpg", quality=82); log("done")
