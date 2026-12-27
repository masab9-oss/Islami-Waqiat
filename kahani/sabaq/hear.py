"""STORY=name hear.py 00 10: listens again to takes that Whisper garbled, in pieces of at most 8 s cut at silences; saves the words if they match the script better."""
import difflib, json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
D = os.path.dirname(os.path.abspath(__file__)) + "/" + os.environ["STORY"]; SR = 16000
hi = [s["hi"] for s in json.load(open(D + "/story.json"))["shots"]]
norm = lambda t: re.sub(r"[^\u0904-\u0939\u0958-\u0961\u093e-\u094c]", "", t.replace("\u093c", ""))
m = WhisperModel("medium", device="cpu", compute_type="int8")
for take in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/voice_parts/{take}.wav", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; h = SR // 100
    r = np.array([np.sqrt((x[k:k + h] ** 2).mean()) for k in range(0, len(x) - h, h)]); q = r < max(.006, .06 * np.percentile(r, 95))
    mids, k = [], 0
    while k < len(q):
        e = k
        while e < len(q) and q[e]: e += 1
        if e - k >= 18: mids.append((k + e) / 200)
        k = max(e, k + 1)
    cuts = [0.0]; end = len(x) / SR
    while end - cuts[-1] > 8:
        c = [t for t in mids if cuts[-1] + 1.5 < t <= cuts[-1] + 8]
        cuts.append(c[-1] if c else cuts[-1] + 8)
    cuts.append(end); ws = []
    for a, b in zip(cuts, cuts[1:]):
        y = np.concatenate([np.zeros(SR // 5, np.float32), x[int(a * SR):int(b * SR)], np.zeros(SR // 2, np.float32)])
        for g in m.transcribe(y, language="hi", word_timestamps=True, condition_on_previous_text=False)[0]:
            ws += [(w.word, max(a, w.start + a - .2), min(b, w.end + a - .2)) for w in g.words]
    p = int(take[0]); s = difflib.SequenceMatcher(None, norm("".join(hi[p * 6:p * 6 + 6])), norm("".join(w[0] for w in ws)), autojunk=False).ratio()
    f = f"{D}/voice_parts/{take}.json"; old = json.load(open(f))["match"]
    if s > old: json.dump({"match": s, "words": ws}, open(f, "w"), ensure_ascii=False)
    print("RESULT", take, f"{old:.0%} -> {s:.0%}", "".join(w[0] for w in ws), flush=True)
