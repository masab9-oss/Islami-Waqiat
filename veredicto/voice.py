"""Narration for Veredicto Portugal (European Portuguese): python voice.py NAME
Each "# take" of s/NAME.txt is one request on the newest Gemini voice model (own free limit; never the Seerah keys).
Whisper hears every take; the times of each paragraph go to voice/NAME.json."""
import base64, difflib, hashlib, json, os, re, subprocess, sys, time, unicodedata, urllib.error, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); V = D + "/voice"
STYLE = ("Native speaker of European Portuguese from Lisbon, Portugal (português de Portugal, never a Brazilian accent): closed unstressed vowels, "
         "'s' at the end of syllables like 'sh'. Serious true-crime documentary narrator, mature, calm and restrained, quiet tension, respectful when speaking of victims. "
         "Same voice, pitch and pace from the first line to the last. Steady natural pace, short pauses between paragraphs, no long silences.")
MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]


def script(name):
    """[(take, chapter title or None, text)] for every paragraph"""
    out, take, ch = [], -1, None
    for l in open(f"{D}/s/{name}.txt", encoding="utf-8").read().splitlines():
        l = l.strip()
        if l == "# take":
            take += 1
        elif l.startswith("# chapter "):
            ch = l[10:]
        elif l:
            out.append((take, ch, l)); ch = None
    return out


def api(model, body):
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=json.dumps(body).encode(),
                               headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_KEY"].strip()})
    return json.loads(urllib.request.urlopen(r, timeout=600).read())


def norm(t):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", t.lower()))


def hear(path):
    from faster_whisper import WhisperModel
    global W
    W = globals().get("W") or WhisperModel("small", device="cpu", compute_type="int8")
    import numpy as np                                        # decoded here: faster-whisper's own reader breaks with new PyAV
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return [(w.word, w.start, w.end) for s in W.transcribe(np.frombuffer(pcm, np.float32), language="pt", word_timestamps=True)[0] for w in s.words or []]


def place(words, texts):
    heard, at = "", []
    for w, a, b in words:
        n = norm(w); heard += n; at += [a + (b - a) * k / max(1, len(n)) for k in range(len(n))]
    full = "".join(map(norm, texts)); m = difflib.SequenceMatcher(None, full, heard, autojunk=False)
    hit = {}
    for i, j, n in m.get_matching_blocks():
        for k in range(n):
            hit[i + k] = j + k
    pos, st, weak = 0, [], []
    for t in texts:
        n = len(norm(t)); h = [p for p in range(pos, pos + n) if p in hit]
        if len(h) < .6 * n:
            weak.append((round(len(h) / n, 2), t[:50]))
        st.append(at[hit[h[0]]] if h else None); pos += n
    return m.ratio(), st, weak


def main(name):
    os.makedirs(V, exist_ok=True); sc = script(name); res = []
    for k in range(sc[-1][0] + 1):
        texts = [t for a, _, t in sc if a == k]
        f = f"{V}/{name}_{k}_{hashlib.sha1('|'.join([STYLE] + texts).encode()).hexdigest()[:8]}.mp3"
        for model, n in [(m, n) for m in MODELS for n in range(2)]:
            if not os.path.exists(f):
                try:
                    r = api(model, {"contents": [{"role": "user", "parts": [{"text": "\n\n".join(texts), "speech_metadata": {"style": STYLE}}]}],
                                    "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": "Charon"}}}})
                    pcm = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
                except urllib.error.HTTPError as e:
                    print(name, k, model, e.code, e.read().decode(errors="replace")[:300].replace("\n", " ")); time.sleep(25); continue
                except Exception as e:  # noqa: BLE001
                    print(name, k, model, str(e)[:200]); time.sleep(10); continue
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "-", "-b:a", "160k", f], input=pcm, check=True)
            ratio, st, weak = place(hear(f), texts)
            sec = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
            print(name, k, model, f"{sec:.0f}s heard {ratio:.0%} weak {weak}", flush=True)
            if ratio > .9 and None not in st and st == sorted(st):
                res.append({"file": os.path.basename(f), "sec": sec, "starts": st, "ratio": ratio}); break
            os.replace(f, f + ".bad")
        else:
            raise SystemExit("voice not possible now")
    json.dump(res, open(f"{V}/{name}.json", "w"))
    for r in res:                                             # does it really sound like Portugal? (advice only)
        try:
            q = subprocess.run(["ffmpeg", "-v", "error", "-ss", "5", "-t", "40", "-i", f"{V}/{r['file']}", "-b:a", "64k", "-f", "mp3", "-"], capture_output=True).stdout
            a = api("gemini-flash-lite-latest", {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/mp3", "data": base64.b64encode(q).decode()}},
                {"text": "Is this Portuguese spoken with a European (Portugal) or a Brazilian accent? Give the accent, a 0-10 score for how native European it sounds, and the clearest sounds that show it."}]}]})
            print("ACCENT", name, a["candidates"][0]["content"]["parts"][0]["text"][:600].replace("\n", " "))
        except Exception as e:  # noqa: BLE001
            print("accent check not possible", str(e)[:120])


if __name__ == "__main__":
    main(sys.argv[1])

