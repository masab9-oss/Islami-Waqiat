"""Joins pictures + voice + effects: square picture on black, title above, word-by-word Roman Urdu captions below.
STORY=name render.py OUT.mp4"""
import difflib, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D))
import sfx
from sfx import SR, _bp, _n, rng
W, H, FPS, TOP = 1080, 1920, 30, 350
YEL, WHT = (255, 221, 64), (255, 255, 255)
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
FA = lambda s: ImageFont.truetype(os.path.join(D, "../../long/assets/fonts/NotoNastaliqUrdu-Bold.ttf"), s)

def bell(n):
    o = np.zeros(n, np.float32)
    for s, f in ((.1, 784), (.55, 622)):
        a = int(s * SR); t = np.arange(max(0, min(n - a, SR))) / SR
        o[a:a + len(t)] += (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5)
    return _n(o)
def door(n):
    o = np.zeros(n, np.float32); a = int(n * .6); k = sfx._thump(.3, 70, .8)[:n - a]; o[a:a + len(k)] += k; return _n(o)
def pour(n):
    t = np.arange(n) / SR
    return _n(_bp(rng.normal(0, 1, n), 500, 3500) * (.6 + .4 * np.sin(2 * np.pi * 9 * t + 3 * np.sin(2 * np.pi * 2.3 * t))))
sfx.FX.update(bell=bell, door=door, pour=pour)
# Masab, 28 Dec: no "tik tik" and no music in the videos. These effects tick (short sharp hits) or play notes, so they are left out.
MUTED = {"plop", "heartbeat", "walk", "run", "flap", "birds", "chicks", "crickets", "lock", "bell", "win", "drone"}

def norm(t): return re.sub(r"[^\u0904-\u0939\u0958-\u0961\u093e-\u094c]", "", t.replace("\u093c", ""))
def word_starts(hi, n_out, heard, sec):
    """Start times of the caption words: Hindi script words located in what Whisper heard, then spread over the Roman words."""
    toks = hi.split(); script, own = "", []
    for k, w in enumerate(toks):
        script += norm(w); own += [k] * len(norm(w))
    h, tm = "", []
    for w, a, b in heard:
        x = norm(w); h += x; tm += [a + (b - a) * q / max(1, len(x)) for q in range(len(x))]
    st = {}
    for i, j, n in difflib.SequenceMatcher(None, script, h, autojunk=False).get_matching_blocks():
        for q in range(n): st.setdefault(own[i + q], tm[j + q])
    cum = np.cumsum([0] + [max(1, len(norm(w))) for w in toks]) / max(1, len(script))
    xs = sorted(st); base = [st[k] if k in st else None for k in range(len(toks))]
    px = [0] + [cum[k] for k in xs if k] + [1]; py = [st.get(0, 0)] + [st[k] for k in xs if k] + [sec]
    py = np.maximum.accumulate(py)
    if n_out == len(toks): return [float(np.interp(cum[k], px, py)) for k in range(n_out)]
    return [float(np.interp(k / n_out, px, py)) for k in range(n_out)]

def main(out):
    D = os.path.join(globals()["D"], os.environ["STORY"])
    st = json.load(open(D + "/story.json")); meta = json.load(open(D + "/voice/words.json"))
    t, segs, tr, words = .15, [], [], []
    for i, (s, m) in enumerate(zip(st["shots"], meta)):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/voice/{i:02d}.wav", "-af", "loudnorm=I=-17:TP=-2:LRA=7", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        v = np.frombuffer(raw, np.float32); L = len(v) / SR
        caps = s["text"].split(); caps_hi = s["hi"]
        ws = word_starts(caps_hi.replace("सल्लल्लाहु अलैहि वसल्लम", "सल्लल्लाहुअलैहिवसल्लम"), len(caps), m["words"], L)
        words.append([(w, t + a) for w, a in zip(caps, ws)])
        segs.append((t, t + L)); tr.append((t, v)); t += L + s.get("gap", .28)
    total = t + .5; n = int(total * SR); voice = np.zeros(n, np.float32)
    for a, v in tr:
        k = int(a * SR); voice[k:k + len(v)] += v[:n - k]
    fx = sfx.mix(n, segs, [{**s, "sfx": [x for x in s.get("sfx", []) if x[0] not in MUTED]} for s in st["shots"]])
    env = np.convolve(np.abs(voice) > .02, np.ones(SR // 5) / (SR // 5), "same")
    mix = np.clip(voice + fx * (1 - .35 * np.clip(env * 3, 0, 1)) * .7, -1, 1)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"/tmp/mix_{os.environ['STORY']}.wav"], input=mix.astype(np.float32).tobytes(), check=True)
    # pictures over time
    cuts = []
    for i, s in enumerate(st["shots"]):
        a = segs[i][0] if i else 0; b = segs[i + 1][0] if i + 1 < len(segs) else total; k = len(s["prompts"])
        fr = s.get("cut", [q / k for q in range(k)])
        cuts += [(a + (b - a) * fr[q] - (.08 if i + q else 0), f"p{i:02d}_{q}", i) for q in range(k)]
    big = {c[1]: Image.open(f"{D}/pics/{c[1]}.jpg").convert("RGB").resize((1260, 1260), Image.LANCZOS) for c in cuts}
    # fixed layer: title
    base = Image.new("RGB", (W, H)); d = ImageDraw.Draw(base)
    one, rest = st["title"].split(" ", 1); parts, f = [(one, YEL), (" " + rest, WHT)], F(66)
    while sum(d.textlength(p, font=f) for p, _ in parts) > 960: f = F(f.size - 2)
    x = (W - sum(d.textlength(p, font=f) for p, _ in parts)) / 2
    for p, c in parts: d.text((x, TOP - 110), p, font=f, fill=c); x += d.textlength(p, font=f)
    # caption strips, one per (phrase, active word)
    f, fa = F(56), FA(50); strips = []
    for i, ws in enumerate(words):
        ph, cur = [], []
        for w, a in ws:
            cur.append((w, a))
            if w[-1] in ",.?" or (w, a) == ws[-1]:            # one clause: split evenly, at most 5 words and one row a time
                k = -(-len(cur) // 5)
                while True:
                    e = [round(len(cur) * q / k) for q in range(k + 1)]
                    if k >= len(cur) or all(d.textlength(" ".join(w for w, _ in cur[x:y]), font=f) + 6 * (y - x) <= 980 for x, y in zip(e, e[1:])): break
                    k += 1
                ph += [cur[x:y] for x, y in zip(e, e[1:])]; cur = []
        flat = [a for p in ph for _, a in p] + [segs[i][1] + .25]; k = 0
        for p in ph:
            show = [w.strip(",.") for w, _ in p]
            fs = lambda w: fa if "\ufdfa" in w else f
            wd = [d.textlength(w, font=fs(w)) for w in show]
            rows, r, acc = [], [], 0
            for q, z in enumerate(wd):
                if r and acc + z > 980: rows.append(r); r, acc = [], 0
                r.append(q); acc += z + 20
            rows.append(r)
            for q in range(len(p)):
                im = Image.new("RGB", (W, 200)); dd = ImageDraw.Draw(im)
                for ri, r in enumerate(rows):
                    x = (W - sum(wd[z] for z in r) - 20 * (len(r) - 1)) / 2
                    for z in r:
                        dd.text((x, 60 + ri * 78), show[z], font=fs(show[z]), fill=YEL if z == q else WHT, anchor="lm"); x += wd[z] + 20
                strips.append((flat[k], flat[k + 1], im)); k += 1
    tag = {}
    for i, s in enumerate(st["shots"]):
        if s.get("ref"):
            im = Image.new("RGB", (W, 60)); ImageDraw.Draw(im).text((W / 2, 30), s["ref"], font=F(30), fill=(165, 165, 165), anchor="mm"); tag[i] = im
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"/tmp/mix_{os.environ['STORY']}.wav", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fr in range(int(total * FPS)):
        tt = fr / FPS; n = max(k for k, c in enumerate(cuts) if c[0] <= tt or k == 0)
        a, b = cuts[n][0], cuts[n + 1][0] if n + 1 < len(cuts) else total; p = min(1, max(0, (tt - a) / (b - a))); e = .5 - .5 * math.cos(math.pi * p) if b - a < 3 else p
        z = [1.0 + .13 * e, 1.13 - .13 * e, 1.08, 1.08][n % 4]; c = min(1260, 1260 / z); m = 1260 - c - .01 if c < 1259.9 else 0; m = max(0, m)
        x0, y0 = {2: (m * e, m / 2), 3: (m * (1 - e), m / 2)}.get(n % 4, (m / 2, m / 2))
        im = base.copy(); im.paste(big[cuts[n][1]].resize((W, W), Image.BILINEAR, box=(x0, y0, x0 + c, y0 + c)), (0, TOP))
        for s0, s1, g in strips:
            if s0 <= tt < s1: im.paste(g, (0, TOP + W + 30)); break
        if cuts[n][2] in tag: im.paste(tag[cuts[n][2]], (0, TOP + W + 235))
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait(); print("done", round(total, 1), "s; cuts", [(c[1], round(c[0], 1)) for c in cuts])
if __name__ == "__main__": main(sys.argv[1])
