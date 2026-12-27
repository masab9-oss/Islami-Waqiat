"""Shorts (1080x1920) cut from the pictures of a long video: python shorts.py FROM   -> out/KEY.mp4 for every short of that video, + sheet."""
import difflib, glob, json, math, os, re, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from voice import D, V, hear, norm, script
W, H, FPS, PH = 1080, 1920, 30, 1920                          # the picture fills the whole screen (27 Dec: 62 % swiped away from the old look with blurred bars and one slow picture)
TOP = 0; SRC = sys.argv[1]; O = D + "/out"; os.makedirs(O, exist_ok=True)
CFG = {k: x for k, x in json.load(open(D + "/shorts.json")).items() if x["from"] == SRC and not {k, "removed_" + k, "held_" + k} & set(json.load(open(D + "/uploaded.json")))}; SET = "shorts_" + SRC if os.path.exists(f"{D}/s/shorts_{SRC}.txt") else "shorts"; SC = script(SET); VO = json.load(open(f"{V}/{SET}.json"))[0]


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
    p = f"{D}/assets/{SRC}/{name}.jpg"; im = Image.open(p).convert("RGB"); r = (H * 1.12) / im.height
    if im.width * r < W * 1.12:
        r = W * 1.12 / im.width
    return cv2.addWeighted(b := np.asarray(im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)), 1.35, cv2.GaussianBlur(b, (0, 0), 3), -.35, 0)


def credit(name):
    if name.startswith("ai_"):
        return "Reconstituição criada com IA"
    s, n = name.rsplit("_", 1); x = json.load(open(f"{D}/probe/{s}.json"))[int(n)]; return f"Foto: {re.sub(r'\s+', ' ', x['by'])[:36] or 'autor desconhecido'} · Commons · {x['lic']}"


SHADE = np.ones(H, np.float32); SHADE[:460] = np.linspace(.45, 1, 460); SHADE[1180:] = np.concatenate([np.linspace(1, .5, 300), np.full(H - 1480, .5)]); SHADE = (SHADE[:, None, None] * 255).astype(np.uint8).repeat(W, 1).repeat(3, 2)      # darker behind the words


def text(lines, size, y, col, stroke, fnt="text", wt=900, maxw=980):
    im = Image.new("RGBA", (W, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(fnt, size, wt)
    while max(d.textlength(t, font=f) for t in lines) > maxw:
        size -= 2; f = font(fnt, size, wt)
    for i, t in enumerate(lines):
        d.text((W / 2, 20 + i * size * 1.14), t, font=f, fill=col, anchor="ma", stroke_width=stroke, stroke_fill=(8, 14, 20))
    a = np.asarray(im)[:H - y]; r = np.where(a[..., 3].any(1))[0]; return a[r[0]:r[-1] + 1], y + int(r[0])


def put(fr, L, o=1.0):
    a, y = L; k = (a[..., 3:].astype(np.float32) / 255 * o); r = fr[y:y + a.shape[0]]; r[:] = (r * (1 - k) + a[..., :3] * k).astype(np.uint8)


def grab(vo, i, wav):
    """sound of paragraph i of a script whose takes are listed in vo"""
    for r in vo:
        n = len(r["starts"])
        if i < n:
            a = max(0, r["starts"][i] - .08); b = r["starts"][i + 1] - .12 if i + 1 < n else r["sec"]
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f"{V}/{r['file']}", "-ar", "48000", "-ac", "1", wav], check=True); return
        i -= n


def lifted(x, wav):
    """the peak of the long video in its own voice: x["cut"] = [[paragraph, first words, last words], ...], closed by the spoken invitation s/cta.txt (full video on the channel + subscribe)"""
    full = script(SRC); fv = json.load(open(f"{V}/{SRC}.json")); inv = script("cta")[0][2]; jobs = [(fv, i, full[i][2], a, b) for i, a, b in x["cut"]] + [(json.load(open(V + "/cta.json")), 0, inv, "", "")]; cmd, fl, said = [], "", []
    for n, (vo, i, tx, a, b) in enumerate(jobs):
        w = f"{O}/part{n}.wav"; grab(vo, i, w); i0 = tx.index(a) if a else 0; i1 = tx.index(b, i0) + len(b) if b else len(tx); said.append(tx[i0].upper() + tx[i0 + 1:i1]); ws = words(tx, w); k0, k1 = len(tx[:i0].split()), len(tx[:i1].split())
        t0 = max(0, ws[k0][1] - .07) if k0 else 0; t1 = f":end={ws[k1][1] - .09:.3f}" if k1 < len(ws) else ""; cmd += ["-i", w]
        fl += f"[{n}:a]atrim=start={t0:.3f}{t1},asetpts=PTS-STARTPTS,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,afade=t=in:d=0.02,apad=pad_dur={.45 if n < len(jobs) - 1 else 0}[p{n}];"
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + cmd + ["-filter_complex", fl + "".join(f"[p{n}]" for n in range(len(jobs))) + f"concat=n={len(jobs)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000[o]", "-map", "[o]", wav], check=True); return " ".join(said)


def wavfile(path):
    """one soft low hit under the first word"""
    import sound, wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(sound.hit("boom") * .32, -1, 1) * 32767).astype(np.int16).tobytes())


def button():
    im = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font("text", 84, 900); w = d.textlength("SUBSCREVA", font=f) / 2 + 60
    d.rounded_rectangle((W / 2 - w, 8, W / 2 + w, 158), 34, fill=(214, 30, 30, 255), outline=(255, 255, 255, 255), width=5); d.text((W / 2, 80), "SUBSCREVA", font=f, fill="white", anchor="mm"); return np.asarray(im), 930


SUB = button(); sheet = []
for key, x in CFG.items():
    wav = f"{O}/{key}.wav"
    if "cut" in x:
        said = lifted(x, wav)
        print("SAID ", said, "\nHEARD", " ".join(w for w, _, _ in hear(wav)), flush=True)      # the joins must not eat a word
    else:
        i = x["par"]; said = SC[i][2]; a = max(0, VO["starts"][i] - .08); b = VO["starts"][i + 1] - .12 if i + 1 < len(VO["starts"]) else VO["sec"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f"{V}/{VO['file']}", "-af", "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000", wav], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav], capture_output=True, text=True).stdout) + .7
    ws = words(said, wav); sent = [0.0] + [ws[n + 1][1] for n in range(len(ws) - 1) if ws[n][0][-1] in ".?!"]
    vis = x["v"]; assert len(vis) == len(sent), (key, len(vis), len(sent)); assert len(vis) == len(sent); keep = [n for n in range(len(vis)) if not n or vis[n] != vis[n - 1]]; vis = [vis[n] for n in keep]; cuts = [sent[n] for n in keep] + [dur]
    segs = []                                                 # (picture, start, end, close?): nothing stands still for more than 2.4 s, the opening changes about every second
    for n, v in enumerate(vis):
        a, b = cuts[n], cuts[n + 1]; o = v.split("|")           # "a|b|c" = several pictures inside one sentence
        if n == 0 and x.get("open"):                          # the opening pictures, one second each, then the sentence goes on
            for q in x["open"]:
                e = min(a + 1.0, b); segs.append((q, a, e, False)); a = e
                if b - a < .8:
                    segs[-1] = segs[-1][:2] + (b, False); a = b; break
            if a >= b:
                continue
        m = max(1, len(o), math.ceil((b - a) / 2.4)); segs += [(o[q % len(o)], a + (b - a) * q / m, a + (b - a) * (q + 1) / m, q // len(o) % 2 == 1) for q in range(m)] if n < len(vis) - 1 else [(o[0], a, b, False)]
    groups, cur = [], []                                      # captions: up to 4 words, never across a sentence
    for n, (w, t) in enumerate(ws):
        cur.append((w, t))
        if len(cur) == 4 or w[-1] in ".?!," or n == len(ws) - 1:
            groups.append(cur); cur = []
    caps = [(g[0][1], groups[n + 1][0][1] if n + 1 < len(groups) else dur, text([" ".join(w for w, _ in g)], 92, 1290, (255, 255, 255, 255), 9)) for n, g in enumerate(groups)]
    hook = text(x["hook"].split("\n"), 78, 82 if "\n" in x["hook"] else 120, (255, 208, 84, 255), 8); logo = text(["Portugal Adormecido"], 50, 1580, (255, 255, 255, 235), 4, "title", 700)
    endc = text(["VÍDEO COMPLETO", "NO CANAL"], 112, 640, (255, 208, 84, 255), 9); ims = {v: base(v) for v, *_ in segs}; crs = {v: text([credit(v)], 27, 1510, (255, 255, 255, 210), 2, wt=500) for v in ims}; big = text(x.get("big", x["hook"]).upper().split("\n"), 190, 560, (255, 214, 64, 255), 14, maxw=1000); boom = f"{O}/boom.wav"; wavfile(boom)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-i", boom, "-filter_complex", "[1:a]apad[v];[v][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9:level=0[o]", "-map", "0:v", "-map", "[o]", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
                            "-t", f"{dur:.2f}", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{O}/{key}.mp4"], stdin=subprocess.PIPE)

    def shot(n, t):
        v, a, b, close = segs[n]; im = ims[v]; u = (t - a) / (b - a); hh, ww = im.shape[:2]; z = (1.28 if close else 1.0) + .10 * u + .10 * max(0, 1 - (t - a) / .18)      # each cut lands with a small push
        q = max(z / 1.12, W / ww, H / hh); fx = x.get("fx", {}).get(v, .5) + (.05 - .10 * u) * (1 if n % 2 else -1); fx = min(1, max(0, fx))
        p = cv2.warpAffine(im, np.float32([[q, 0, -(ww * q - W) * fx], [0, q, -(hh * q - H) * .45]]), (W, H), flags=cv2.INTER_LINEAR); f = cv2.multiply(p, SHADE, scale=1 / 255); put(f, crs[v]); return f
    N = int(dur * FPS); pick = {6, int(1.3 * FPS), int(2.4 * FPS), int(N * .35), int(N * .6), N - 40}
    for k in range(N):
        t = k / FPS; n = max(m for m in range(len(segs)) if segs[m][1] <= t + 1e-6); f = shot(n, t)
        if t < 1.7:                                            # the promise, huge, from the very first frame
            put(f, big, min(1, (1.7 - t) / .15))
        else:
            put(f, hook)
        last = t >= cuts[-2]
        put(f, logo)
        if last:
            put(f, endc, min(1, (t - cuts[-2]) / .25)); put(f, SUB, min(1, max(0, (t - cuts[-2] - .5) / .25)))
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
