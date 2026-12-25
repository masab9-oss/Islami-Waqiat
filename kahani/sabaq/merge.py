"""STORY=name merge.py 00 10 21 30: chosen takes -> voice/NN.wav + voice/words.json. Cuts in the silence between lines, long pauses shortened."""
import difflib, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)) + "/" + os.environ["STORY"]; os.makedirs(D + "/voice", exist_ok=True); SR = 24000
hi = [s["hi"] for s in json.load(open(D + "/story.json"))["shots"]]
norm = lambda t: re.sub(r"[^\u0904-\u0939\u0958-\u0961\u093e-\u094c]", "", t.replace("\u093c", ""))
def quiet(x):
    h = SR // 100; r = np.array([np.sqrt((x[k:k + h] ** 2).mean()) for k in range(0, len(x) - h, h)]); return r < max(.006, .06 * np.percentile(r, 95))
meta = []
for take in sys.argv[1:]:
    p = int(take[0]); L = hi[p * 6:p * 6 + 6]; ws = json.load(open(f"{D}/voice_parts/{take}.json"))["words"]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/voice_parts/{take}.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32)
    h, tm = "", []
    for w, a, b in ws:
        n = norm(w); h += n; tm += [a + (b - a) * q / max(1, len(n)) for q in range(len(n))]
    at = {i + q: j + q for i, j, n in difflib.SequenceMatcher(None, "".join(map(norm, L)), h, autojunk=False).get_matching_blocks() for q in range(n)}
    q, pos, cuts = quiet(x), 0, [0]
    for l in L[:-1]:
        pos += len(norm(l)); g = next(pos + k for k in range(12) if pos + k in at); guess = tm[max(0, at[g] - (g - pos))]
        cost = lambda k, e: min(e - k, 40) / 40 - 1.5 * abs((k + e) / 200 + .1 - guess); best = None; k = max(0, int((guess - .9) * 100))
        while k < min(len(q), int((guess + .5) * 100)):      # long silence close to the guessed start of the next line
            if q[k]:
                e = k
                while e < len(q) and q[e]: e += 1
                if e - k >= 8 and (best is None or cost(k, e) > cost(*best)): best = (k, e)
                k = e
            k += 1
        assert best, (take, l, guess, best)
        cuts.append((best[0] + best[1]) / 200)
    cuts.append(len(x) / SR)
    for a, b in zip(cuts, cuts[1:]):
        y = x[int(a * SR):int(b * SR)]; qq = quiet(np.pad(y, (0, SR // 100))) if len(y) else []
        on = np.where(~quiet(x)[int(a * 100):int(b * 100)])[0]; s, e = max(0, on[0] - 4), on[-1] + 8
        qs = quiet(x)[int(a * 100):int(b * 100)]; keep = np.ones(len(y), bool); k = s
        while k < e:                                          # a pause inside a line: at most 0.32 s
            if qs[min(k, len(qs) - 1)]:
                z = k
                while z < min(e, len(qs)) and qs[z]: z += 1
                if z - k > 32: keep[(k + 16) * SR // 100:(z - 16) * SR // 100] = False
                k = max(z, k + 1)
            else: k += 1
        keep[:s * SR // 100] = False; keep[e * SR // 100:] = False
        new = np.cumsum(keep) / SR; i = len(meta)
        t = lambda v: float(new[min(len(new) - 1, max(0, int((v - a) * SR)))])
        sf.write(f"{D}/voice/{i:02d}.wav", y[keep], SR)
        meta.append({"sec": float(keep.sum() / SR), "words": [(w, t(u), t(v)) for w, u, v in ws if a <= (u + v) / 2 < b]})
        print(i, f"{meta[-1]['sec']:.1f}s", "".join(w[0] for w in meta[-1]["words"]))
json.dump(meta, open(D + "/voice/words.json", "w"), ensure_ascii=False); print("total", round(sum(m["sec"] for m in meta), 1))
