"""Test: the whole Ammi story in ONE request on a Gemini voice model no channel uses yet. Uploads nothing.
Usage: try.py MODEL OUT. Prints length, what Whisper heard, and the model's own daily free limit."""
import base64, difflib, json, os, re, subprocess, sys, time, urllib.error, urllib.request
import numpy as np

MODEL, OUT = sys.argv[1:3]
KEY = os.environ["GEMINI_KEY"].strip()
SR = 24000
calls = 0


def ask(text):
    global calls
    calls += 1
    body = {"contents": [{"parts": [{"text": text}]}], "generationConfig": {
        "responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=240).read())
        c = (r.get("candidates") or [{}])[0]
        if "content" not in c:
            return None, "no audio: " + str(c.get("finishReason"))
        return base64.b64decode(c["content"]["parts"][0]["inlineData"]["data"]), c.get("finishReason")
    except urllib.error.HTTPError as e:
        return None, (e.code, e.read().decode()[:3000])


s = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ammi1.json")))
lines = [x["text"] for x in s["shots"]]
style = s["voice_style"] + " Read ONLY the given text, word for word."
raw = None
for n in range(0 if os.path.exists(OUT) else 2):
    t0 = time.time()
    raw, why = ask(style + "\n\n" + "\n\n".join(lines))
    print("RESULT full story", MODEL, why if raw is None else f"{len(raw) / 2 / SR:.1f}s of voice, took {time.time() - t0:.0f}s, {why}", flush=True)
    if raw:
        break
if raw:
    open("a.pcm", "wb").write(raw)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "a.pcm", "-b:a", "128k", OUT], check=True)
    v = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = SR // 50
    q = [float(np.sqrt(np.mean(v[i:i + hop] ** 2))) < 0.006 for i in range(0, len(v) - hop, hop)]
    run = best = 0
    for x in q:
        run = run + 1 if x else 0
        best = max(best, run)
    print(f"RESULT longest silence {best / 50:.1f}s; loudness by quarter",
          [round(float(np.sqrt(np.mean(p ** 2))), 3) for p in np.array_split(v, 4)])

if os.path.exists(OUT):
    from faster_whisper import WhisperModel
    seg, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(OUT, language="ur")
    seg = list(seg)
    heard = " ".join(x.text for x in seg)
    norm = lambda t: re.sub(r"[^\w]", "", t.replace("ي", "ی").replace("ك", "ک"))
    print("RESULT heard:", " | ".join(f"{x.start:.1f} {x.text.strip()}" for x in seg))
    m = difflib.SequenceMatcher(None, norm("".join(lines)), norm(heard), autojunk=False)
    print("RESULT letters matching script: %.0f%%" % (100 * m.ratio()))
