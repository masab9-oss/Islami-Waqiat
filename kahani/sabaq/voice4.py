"""Voice by VoxCPM2 (open model, runs on this machine, no key, no limit). One designed speaker for every line.
Each line is heard by Whisper; saves voice/NN.wav and voice/words.json (word times)."""
import sys, difflib, json, os, re, subprocess, time
import numpy as np, soundfile as sf
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
D = os.path.dirname(os.path.abspath(__file__)); K = int(sys.argv[1]); V = D + f"/voice_s{K}"; import torch; torch.manual_seed(7); os.makedirs(V, exist_ok=True)
st = json.load(open(D + "/joota.json"))
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False); sr = m.tts_model.sample_rate
w = WhisperModel("medium", device="cpu", compute_type="int8")
def hear(p):   # decoded here: faster-whisper's own reader breaks with the runner's PyAV
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
norm = lambda t: re.sub(r"[^\u0904-\u0939\u0958-\u0961\u093e-\u094c]", "", t.replace("\u093c", ""))
DESC = "(A warm young South Asian man, deep calm voice, talking quietly and sincerely to a close friend, clear natural pace)"
ref, meta, t0 = None, [], time.time()
for i, s in enumerate(st["shots"]):
    if i and i % 4 != K: continue      # four machines, each makes line 0 (same seed = same speaker) and a quarter of the rest
    best = None
    for n in range(2):
        kw = {"reference_wav_path": ref} if ref else {}
        a = np.asarray(m.generate(text=("" if ref else DESC) + s["hi"], cfg_value=2.0, inference_timesteps=10, **kw), np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - sr // 25): nz[-1] + sr // 12]
        sf.write("t.wav", a, sr)
        ws = [(x.word, x.start, x.end) for g in w.transcribe(hear("t.wav"), language="hi", word_timestamps=True)[0] for x in g.words]
        r = difflib.SequenceMatcher(None, norm(s["hi"]), norm("".join(x[0] for x in ws)), autojunk=False).ratio()
        rate = len(a) / sr / max(1, len(s["hi"]))
        score = r - (0.3 if rate > 0.16 else 0)
        if best is None or score > best[0]: best = (score, a, ws, r)
        if score > 0.85: break
    _, a, ws, r = best
    sf.write(f"{V}/{i:02d}.wav", a, sr)
    if ref is None: ref = f"{V}/{i:02d}.wav"
    # pitch, to see that one speaker is kept
    f = []
    for k in range(0, len(a) - sr // 20, sr // 20):
        x = a[k:k + sr // 20]
        if np.sqrt((x ** 2).mean()) < .03: continue
        c = np.correlate(x, x, "full")[len(x) - 1:]; lo, hi = sr // 350, sr // 70
        q = lo + int(c[lo:hi].argmax())
        if c[q] > .5 * c[0]: f.append(sr / q)
    meta.append({"i": i, "sec": len(a) / sr, "match": round(r, 2), "pitch": round(float(np.median(f))) if f else 0, "words": ws})
    json.dump(meta, open(V + "/words.json", "w"), ensure_ascii=False)
    print("RESULT", i, f"{len(a) / sr:.1f}s", f"match {r:.0%}", "pitch", meta[-1]["pitch"], "tries", n + 1, "|", "".join(x[0] for x in ws), f"[{time.time() - t0:.0f}s]", flush=True)
json.dump(meta, open(V + "/words.json", "w"), ensure_ascii=False)
