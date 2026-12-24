"""Whole story voice in ONE request (Gemini 3.8 voice models, same Charon). Masab chose this voice 23 Dec.
These models have their own free limit, apart from the older models the Shorts use.
3.8 reads everything in "text" aloud, so the style goes in speech_metadata, never in the text.
Each take is heard by Whisper before it is used, and Whisper's word times say where each picture starts."""
import base64
import difflib
import hashlib
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request

import numpy as np

MODELS = ["gemini-3.8-flash-lite-tts", "gemini-3.8-flash-tts"]   # lite first: the sample Masab approved
CTA = ("سبسکرائب", "subscribe", "فالو", "follow", "چینل")
SR = 24000
_whisper = None


def request(model, text, style):
    body = {"contents": [{"role": "user", "parts": [{"text": text, "speech_metadata": {"style": style}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": "Charon"}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json",
                                          "x-goog-api-key": os.environ.get("GEMINI_KEY", "").strip()})
    r = json.loads(urllib.request.urlopen(req, timeout=240).read())
    return base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])


def norm(t):
    return re.sub(r"[^\w]|_", "", t.lower().replace("ي", "ی").replace("ك", "ک"))


def hear(path):
    """[(word, start, end)] as Whisper heard them."""
    global _whisper
    from faster_whisper import WhisperModel
    if _whisper is None:
        _whisper = WhisperModel("medium", device="cpu", compute_type="int8")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    seg, _ = _whisper.transcribe(a, language="ur", word_timestamps=True)
    return [(w.word, w.start, w.end) for s in seg for w in (s.words or [])]


def place(words, texts):
    """Match what was heard with the script. Returns (start time of each line, problem or None)."""
    script = "".join(norm(t) for t in texts)
    heard, times = "", []
    for w, a, b in words:
        n = norm(w)
        heard += n
        times += [a + (b - a) * k / max(1, len(n)) for k in range(len(n))]
    m = difflib.SequenceMatcher(None, script, heard, autojunk=False)
    if m.ratio() < 0.88:
        return None, f"only {m.ratio():.0%} of the script heard"
    if len(heard) > 1.12 * len(script):
        return None, "extra words in the voice"
    at = {}
    for i, j, n in m.get_matching_blocks():
        for k in range(n):
            at[i + k] = j + k
    starts, pos = [], 0
    for t in texts:
        n = len(norm(t))
        hits = [p for p in range(pos, pos + n) if p in at]
        if len(hits) < 0.55 * n:
            return None, f"line not heard properly: {t[:40]}"
        starts.append(max(0, at[hits[0]] - (hits[0] - pos)))
        pos += n
    if any(b <= a for a, b in zip(starts, starts[1:])):
        return None, "lines heard in the wrong order"
    if any(w in heard[: starts[-1]] for w in map(norm, CTA)):
        return None, "subscribe/follow before the last line"
    return [times[j] for j in starts], None


def pauses(v):
    """Middle of every silence of 0.2 s or more."""
    hop = SR // 50
    rms = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v) - hop, hop)])
    quiet, out, i = rms < 0.008, [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - i >= 10:
            out.append((i + j) / 100)
        i = max(j, i + 1)
    return out


def make(story, folder, pcm, log, f_style=""):
    """(voice, [(start, end) per line]) or None, then the older way of voicing is used."""
    texts = [s.get("say") or s["text"] for s in story["shots"]]
    fwords = [w for s in story["shots"] for w in s.get("f_words", [])]
    style = story["voice_style"] + (f_style if fwords else "")
    times = os.path.join(folder, "one_times.json")
    saved = os.path.join(folder, "one_" + hashlib.sha1((style + "|".join(texts)).encode()).hexdigest()[:16] + ".mp3")
    if not os.path.exists(saved) and os.path.isdir(folder) and any(not f.startswith("one_") for f in os.listdir(folder)):
        return None                                        # this story already has a voice made in parts: keep it
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        log("one take: no Whisper here, old way")
        return None
    letters = sum(len(t) for t in texts)

    def check(path):
        v = pcm(path)
        nz = np.where(np.abs(v) > 0.01)[0]
        if not len(nz):
            return None, "silent"
        v = v[max(0, nz[0] - 1200): nz[-1] + 2400]
        sec = len(v) / SR
        if not 0.045 * letters <= sec <= 0.12 * letters:
            return None, f"length {sec:.1f}s is wrong"
        tmp = path + ".check.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", tmp],
                       input=v.astype(np.float32).tobytes(), check=True)
        words = hear(tmp)
        starts, bad = place(words, texts)
        os.remove(tmp)
        if bad:
            return None, bad
        ps, cuts = pauses(v), [0.0]
        for s in starts[1:]:                               # cut in the pause just before the line's first word
            near = [p for p in ps if s - 1.0 <= p <= s + 0.35 and p > cuts[-1]]
            cuts.append(min(near, key=lambda p: abs(p - s)) if near else max(s - 0.05, cuts[-1] + 0.1))
        cuts.append(sec)
        json.dump({"cuts": [round(float(c), 3) for c in cuts], "words": [[w, round(float(a), 2), round(float(b), 2)] for w, a, b in words]},
                  open(times, "w", encoding="utf-8"), ensure_ascii=False)   # for checking by hand: when each line and word is said
        return (v, list(zip(cuts, cuts[1:]))), None

    if os.path.exists(saved):
        ok, bad = check(saved)
        log("one take: saved voice", bad or "ok")
        if ok:
            return ok
    for model in MODELS:
        for _ in range(2):
            path = os.path.join(folder, "try.mp3")
            try:
                raw = request(model, "\n\n".join(texts), style)
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="replace")
                log("one take", model, "failed:", e.code, "daily limit" if "PerDay" in msg else msg[:150].replace("\n", " "))
                if "PerDay" in msg:
                    break
                time.sleep(30)
                continue
            except Exception as e:  # noqa: BLE001
                log("one take", model, "failed:", str(e)[:150])
                continue
            os.makedirs(folder, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "128k", path],
                           input=raw, check=True)
            ok, bad = check(path)
            log("one take", model, bad or f"ok, {len(ok[0]) / SR:.1f}s")
            if ok and fwords:                              # ف must be the English F, never the Hindi "ph"
                from f_check import f_sound
                fs = f_sound(path, fwords)
                if not fs:
                    log("one take: F SOUND NOT CHECKED (no answer), check it by hand")
                elif "ph" in fs.values():
                    log(f"one take: F sound not right {fs}, again")
                    ok = None
            if ok:
                os.replace(path, saved)
                return ok
            os.remove(path)
    log("one take: not possible today, old way")
    return None
