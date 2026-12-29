#!/usr/bin/env python3
"""Build a long episode from Masab's own Flow pictures/clips in library/clips.

long/<ep>_map.json says which library file goes on which beat (1-based beat numbers).
Stills get a slow, eased camera move (zoom / pan), soft drifting sand-dust, paper grain and
a vignette, so they feel alive in the matte ink style. Clips are used without their audio.
Voice (Gemini Charon), subtitles, map, Surah card, nasheed and logo come from make_long.py.
"""
import json, math, os, random, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import make_long as M

W, H, FPS = M.W, M.H, M.FPS
DUST = os.path.join(M.OUT, "dust.mp4")


def make_dust(seconds=12):
    """A seamless loop of soft warm sand specks drifting right and slightly up (black background, for screen blend)."""
    if os.path.exists(DUST):
        return DUST
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(7); n = int(seconds * FPS); fd = DUST + "_f"; os.makedirs(fd, exist_ok=True)
    pts = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.2, 4.5), rnd.uniform(0.25, 1.0), rnd.uniform(0, 6.28))
           for _ in range(140)]
    for f in range(n):
        t = f / n
        im = Image.new("RGB", (W // 2, H // 2), 0); dr = ImageDraw.Draw(im)
        for x, y, r, sp, ph in pts:
            px = (x + t * W * sp) % W; py = (y - t * H * 0.25 * sp + 18 * math.sin(2 * math.pi * t * 2 + ph)) % H
            a = int(150 * (0.5 + 0.5 * math.sin(2 * math.pi * t + ph)))
            dr.ellipse([px / 2 - r, py / 2 - r, px / 2 + r, py / 2 + r], fill=(a, int(a * 0.85), int(a * 0.62)))
        im.filter(ImageFilter.GaussianBlur(1.6)).save(os.path.join(fd, f"{f:04d}.png"))
    M.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(fd, "%04d.png"),
           "-vf", f"scale={W}:{H}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", DUST])
    return DUST


LOOK = "eq=saturation=0.92:contrast=1.03,noise=alls=7:allf=t,vignette=PI/5"


def shot_from_image(img, d, out, k):
    """Eased Ken Burns move + dust + grain."""
    n = max(2, int(d * FPS) + 1); e = f"(0.5-0.5*cos(PI*on/{n}))"   # ease in-out 0..1
    moves = [f"z='1.0+0.10*{e}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
             f"z='1.10-0.10*{e}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
             f"z=1.10:x='(iw-iw/zoom)*{e}':y='(ih-ih/zoom)*0.5'",
             f"z=1.10:x='(iw-iw/zoom)*(1-{e})':y='(ih-ih/zoom)*0.5'",
             f"z='1.04+0.06*{e}':x='(iw-iw/zoom)*(0.3+0.4*{e})':y='(ih-ih/zoom)*(0.6-0.2*{e})'"]
    dust = make_dust(); off = (k * 2.3) % 10
    M.enc(["-loop", "1", "-i", img, "-stream_loop", "-1", "-ss", f"{off:.2f}", "-i", dust, "-t", f"{d:.2f}",
           "-filter_complex",
           f"[0:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
           f"zoompan={moves[k % len(moves)]}:d={n}:s={W}x{H}:fps={FPS},setsar=1,format=gbrp[bg];"
           f"[1:v]fps={FPS},format=gbrp,setsar=1[du];"
           f"[bg][du]blend=all_mode=screen:all_opacity=0.6,format=yuv420p,{LOOK},fade=t=in:d=0.3,fade=t=out:st={max(0, d-0.3):.2f}:d=0.3"], out)


def shot_from_clip(clip, d, out):
    M._shot_from_clip_orig(clip, d, out + ".raw.mp4")
    M.enc(["-i", out + ".raw.mp4", "-vf", LOOK], out); os.remove(out + ".raw.mp4")


CHARON_MODELS = ["gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview"]
PAUSE = ("Keep exactly the same voice, pitch, pace and warmth from the first line to the last. "
         "Between paragraphs, take a short calm pause of about one second before continuing. ")
INNER_MAX = 0.8   # Masab 24 Dec: long silences inside the narration felt like gaps; any pause longer than this is shortened
INNER_KEEP = 0.5
GAP = 0.45     # natural gap kept between beats after the long marker pauses are shortened
CUTS = {}      # audio file -> beat boundaries found before shortening
GROUPS = []   # beat texts of each voice part, filled in main()


PART_CHARS = int(os.environ.get("PART_CHARS", "1300"))   # 24 Dec: one request for a whole episode (3809 chars) is refused by 2.5-flash-tts (OTHER) and halves come back cut; keep ~1300-char parts
CACHE = os.path.join(HERE, "voice_cache")   # saved Charon parts, reused on every rebuild (no Gemini call)


def _keys():
    """GEMINI_KEY first; GEMINI_KEY_2 (another Google account, same Charon voice) only if that secret is set."""
    return [k for k in (os.environ.get("GEMINI_KEY", "").strip(), os.environ.get("GEMINI_KEY_2", "").strip()) if k]


def _cache_path(text, model):
    import hashlib
    import gemini_tts
    h = hashlib.sha1(("|".join([model, "Charon", gemini_tts.STYLE, PAUSE, text])).encode("utf-8")).hexdigest()[:16]
    return os.path.join(CACHE, f"{h}.flac")


def _speak_one(text, path, model):
    import base64, shutil, time, urllib.request
    import gemini_tts
    cp = _cache_path(text, model)
    if os.path.exists(cp):
        M.run(["ffmpeg", "-y", "-v", "error", "-i", cp, path]); print("voice part from cache", os.path.basename(cp), flush=True)
        return True
    body = {"contents": [{"parts": [{"text": gemini_tts.STYLE.replace("\n\n", " ") + PAUSE + "\n\n" + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}}}}
    for attempt in range(2):
        for key in _keys():
            try:
                req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
                r = json.loads(urllib.request.urlopen(req, timeout=900).read())
                c0 = (r.get("candidates") or [{}])[0]
                if "content" not in c0:
                    print("no audio:", c0.get("finishReason"), json.dumps(r.get("promptFeedback", {}))[:200], "chars", len(text), flush=True)
                pcm = base64.b64decode(c0["content"]["parts"][0]["inlineData"]["data"])
                if len(pcm) > 48000:
                    open(path + ".pcm", "wb").write(pcm)
                    M.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", path + ".pcm", path])
                    os.remove(path + ".pcm")
                    os.makedirs(CACHE, exist_ok=True)
                    M.run(["ffmpeg", "-y", "-v", "error", "-i", path, cp])      # keep it for next time
                    return True
            except Exception as e:  # noqa: BLE001
                print("charon", model, "key", _keys().index(key) + 1, "try", attempt + 1, str(e)[:120], flush=True)
        time.sleep(30 * (attempt + 1))
    return False


def _speak_split(texts, path, model, depth=0):
    """Gemini sometimes refuses one exact text (finishReason OTHER, no audio) every time - that is NOT the daily
    limit (13 Dec Ep10 part 2). Then speak the part in two halves (at beat boundaries) and join them."""
    if _speak_one("\n\n".join(texts), path, model):
        return True
    if len(texts) < 2 or depth > 3:
        return False
    h = len(texts) // 2
    a, b = path + ".a.wav", path + ".b.wav"
    print(f"part refused; speaking it in 2 halves ({h} + {len(texts) - h} beats)", flush=True)
    if not (_speak_split(texts[:h], a, model, depth + 1) and _speak_split(texts[h:], b, model, depth + 1)):
        return False
    lst = path + ".txt"
    open(lst, "w").write(f"file '{os.path.abspath(a)}'\nfile '{os.path.abspath(b)}'\n")
    M.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "24000", "-ac", "1", path])
    return True


ONE_MODELS = ["gemini-3.8-flash-lite-tts", "gemini-3.8-flash-tts"]   # Masab 24 Dec: whole episode in ONE voice take (no tone change)
ONE_STYLE = ("Read this Urdu script like a warm, natural human storyteller with real emotion: soft and calm, sad or tense "
             "in hard moments, hopeful at good moments, Pakistani Urdu accent. Keep exactly the same voice, pitch, pace "
             "and warmth from the first line to the last. Short calm pauses between paragraphs, never long silences.")


ONE_MAX = int(os.environ.get("ONE_MAX", "4000"))
TAKE_CACHE = {}


def _take(model, texts, p):
    """One voice request for these beats on this model (cached). Returns the wav, or None."""
    import base64, hashlib, time, urllib.error, urllib.request
    text = "\n\n".join(texts)
    cp = os.path.join(CACHE, "one_" + hashlib.sha1("|".join([model, ONE_STYLE, text]).encode()).hexdigest()[:16] + ".flac")
    for attempt in range(2):
            if os.path.exists(cp):
                M.run(["ffmpeg", "-y", "-v", "error", "-i", cp, p]); print("one take from cache", os.path.basename(cp), flush=True)
            else:
                body = {"contents": [{"role": "user", "parts": [{"text": text, "speech_metadata": {"style": ONE_STYLE}}]}],
                        "generationConfig": {"responseModalities": ["AUDIO"],
                                             "speechConfig": {"voiceConfig": {"voice": "Charon"}}}}
                pcm, day = None, False
                for key in _keys():
                    try:
                        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                                     data=json.dumps(body).encode(),
                                                     headers={"Content-Type": "application/json", "x-goog-api-key": key})
                        r = json.loads(urllib.request.urlopen(req, timeout=900).read())
                        c0 = (r.get("candidates") or [{}])[0]
                        if "content" not in c0:
                            print("one take", model, "no audio:", c0.get("finishReason"), flush=True); continue
                        pcm = base64.b64decode(c0["content"]["parts"][0]["inlineData"]["data"]); break
                    except urllib.error.HTTPError as e:
                        msg = e.read().decode(errors="replace")
                        day = day or "PerDay" in msg
                        print("one take", model, "key", _keys().index(key) + 1, e.code, msg[:150].replace("\n", " "), flush=True)
                    except Exception as e:  # noqa: BLE001
                        print("one take", model, "key", _keys().index(key) + 1, str(e)[:150], flush=True)
                if not pcm or len(pcm) < 48000:
                    if day:
                        return None
                    time.sleep(30); continue
                open(p + ".pcm", "wb").write(pcm)
                M.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", p + ".pcm", p])
                os.remove(p + ".pcm")
            sec, letters = M.dur(p), sum(len(t) for t in texts)
            bad = [] if 0.045 * letters <= sec <= 0.12 * letters else [f"length {sec:.0f}s for {letters} letters"]
            if bad:
                print("one take", model, "not complete:", "; ".join(bad[:5]), flush=True)
                if os.path.exists(cp):
                    os.remove(cp)
                continue
            os.makedirs(CACHE, exist_ok=True)
            if not os.path.exists(cp):
                M.run(["ffmpeg", "-y", "-v", "error", "-i", p, cp])
            TAKE_CACHE[p] = cp
            return p
    return None


def _one_take():
    """Whole episode voice in ONE request on the Gemini 3.8 voice models (style goes in speech_metadata, never in
    the text, or it is read aloud). Whisper checks every line; the take is then cut into the usual parts so the
    rest of the build is unchanged. Returns the part files, or None (then the old part-by-part way is used)."""
    import base64, hashlib, time, urllib.error, urllib.request
    alltexts = [t for g in GROUPS for t in g]
    # Masab 29 Dec: episodes are now 20-25 min (~17k letters), too long for one request. Long scripts go in a few
    # takes of <= ONE_MAX letters (split between parts), ALL on the same model and style, joined with a short pause.
    takes, cur = [], []
    for g in GROUPS:
        if cur and sum(len(t) for t in cur + g) > ONE_MAX:
            takes.append(cur); cur = []
        cur = cur + g
    takes.append(cur)
    for model in ONE_MODELS:
        files = []
        for k, tk in enumerate(takes):
            f = _take(model, tk, os.path.join(M.OUT, f"voice_take{k}.wav"))
            if not f:
                print("one take", model, f"take {k + 1}/{len(takes)} failed; trying all takes with the next model", flush=True)
                break
            files.append(f)
        else:
            p = os.path.join(M.OUT, "voice_all.wav")
            if len(files) == 1:
                shutil.copy(files[0], p)
            else:
                gap = os.path.join(M.OUT, "gap.wav")
                M.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.6", gap])
                lst = p + ".txt"
                open(lst, "w").write("".join(f"file '{os.path.abspath(x)}'\n" + (f"file '{os.path.abspath(gap)}'\n" if i < len(files) - 1 else "")
                                             for i, x in enumerate(files)))
                M.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "24000", "-ac", "1", p])
            bad = heard_problems(alltexts, p)
            if bad:
                print("one take", model, "not complete:", "; ".join(bad[:5]), flush=True)
                for x in files:
                    if os.path.exists(TAKE_CACHE.get(x, "")):
                        os.remove(TAKE_CACHE[x])
                continue
            full = tighten(p, alltexts)
            c = CUTS[full]
            import numpy as np
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", full, "-ac", "1", "-ar", "24000", "-f", "s16le", "-"],
                                 capture_output=True, check=True).stdout
            v = np.frombuffer(raw, np.int16)
            out, i0 = [], 0
            for g, texts in enumerate(GROUPS):      # cut the one take into the usual parts, at the pause between beats
                i1 = i0 + len(texts)
                a, b = c[i0], c[i1]
                f = os.path.join(M.OUT, f"voice{g}_one.wav"); tmp = f + ".raw"
                v[int(a * 24000):int(b * 24000)].tofile(tmp)
                M.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", tmp, f]); os.remove(tmp)
                CUTS[f] = [min(x - a, M.dur(f)) for x in c[i0:i1 + 1]]
                out.append(f); i0 = i1
            print("voice: ONE take,", model, f"{M.dur(full):.0f}s, cut into", len(out), "parts", flush=True)
            sync_report(out)
            return out
    print("one take not possible now; old part-by-part way", flush=True)
    return None


def tts_charon_only(groups_text):
    """Only Gemini Charon, and the SAME model for every part (so the voice never changes).
    A model that already has saved parts is tried first, so rebuilds cost no Gemini calls."""
    order = sorted(CHARON_MODELS, key=lambda m: -sum(os.path.exists(_cache_path("\n\n".join(t), m)) for t in GROUPS))
    if not any(all(os.path.exists(_cache_path("\n\n".join(t), m)) for t in GROUPS) for m in CHARON_MODELS) \
            and os.environ.get("ONE_TAKE", "1") == "1":
        out = _one_take()
        if out:
            return out
        raise SystemExit("ONE-TAKE voice not possible now (daily free limit?). Not using the old part-by-part voice "
                         "(Masab 24 Dec: the voice must not change mid-episode). The build retries after the limit resets.")
    for model in order:
        files = []
        for g, texts in enumerate(GROUPS):
            p = os.path.join(M.OUT, f"voice{g}.wav")
            ok = False
            for attempt in range(3):     # Gemini sometimes skips or garbles a sentence: listen, and remake that part
                if not _speak_split(texts, p, model):
                    break
                bad = heard_problems(texts, p)
                if not bad:
                    ok = True; break
                print(f"part {g + 1} voice not complete ({'; '.join(bad)}); making it again", flush=True)
                cp = _cache_path("\n\n".join(texts), model)
                if os.path.exists(cp):
                    os.remove(cp)
            if not ok:
                print(f"model {model} failed on part {g + 1}; trying all parts with the next model", flush=True); break
            files.append(p)
        else:
            print("voice: Gemini Charon", model, "for all", len(files), "parts", flush=True)
            out = [tighten(f, texts) for f, texts in zip(files, GROUPS)]
            sync_report(out)
            return out
    raise SystemExit("Gemini Charon voice failed (daily free limit?); parts made so far are saved for next time. No other voice is used.")


def find_cuts(texts, audio):
    """Cut the part at the real pauses between beats: pick len(texts)-1 silences, in order,
    that are long and close to where the text length says the beat should end."""
    import re as _re
    L = M.dur(audio)
    err = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=noise=-35dB:d=0.3", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in _re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in _re.findall(r"silence_end: ([\d.]+)", err)]
    sil = [((a + b) / 2, b - a) for a, b in zip(st, en) if 0.5 < (a + b) / 2 < L - 0.5]
    n = len(texts) - 1
    if n == 0:
        return [], sil
    tot = sum(len(t) for t in texts); acc, est = 0, []
    for t in texts[:-1]:
        acc += len(t); est.append(L * acc / tot)
    m = len(sil)
    if m < n:
        cuts = est
    else:   # dynamic programming: best increasing choice of n silences
        NEG = -1e9
        best = [[NEG] * m for _ in range(n)]; prev = [[-1] * m for _ in range(n)]
        sc = lambda k, j: sil[j][1] * 2.0 - 0.25 * abs(sil[j][0] - est[k])
        for j in range(m):
            best[0][j] = sc(0, j)
        for k in range(1, n):
            run_best, run_arg = NEG, -1
            for j in range(m):
                if j - 1 >= 0 and best[k - 1][j - 1] > run_best:
                    run_best, run_arg = best[k - 1][j - 1], j - 1
                if run_arg >= 0:
                    best[k][j] = run_best + sc(k, j); prev[k][j] = run_arg
        j = max(range(m), key=lambda j: best[n - 1][j]); pick = []
        for k in range(n - 1, -1, -1):
            pick.append(j); j = prev[k][j]
        cuts = [sil[j][0] for j in reversed(pick)]
    return cuts, sil


_WHISPER = []
_ALIGNED = {}
END = {}       # voice part -> where the last scripted word ends
SYNC_PROBLEMS = []   # filled by align_cuts; the build stops if anything here


def _norm(t):
    """Urdu text -> bare letters only, so the script and Whisper's transcript can be compared."""
    import re as _re
    t = _re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED]", "", t)
    for a, b in (("ي", "ی"), ("ى", "ی"), ("ے", "ی"), ("ۓ", "ی"), ("ئ", "ی"), ("ك", "ک"), ("ه", "ہ"), ("ة", "ہ"),
                 ("ۃ", "ہ"), ("ھ", "ہ"), ("ؤ", "و"), ("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ٹ", "ت"), ("ڈ", "د"), ("ڑ", "ر")):
        t = t.replace(a, b)
    return "".join(ch for ch in t.lower() if ch.isalpha())


def align_cuts(texts, audio):
    """Find where each beat really starts in the voice: Whisper transcribes the part with word times,
    the script is matched letter by letter to the transcript, and every cut goes in the pause between
    the last word of one beat and the first word of the next. Problems go to SYNC_PROBLEMS."""
    key = (audio, os.path.getmtime(audio), tuple(texts))
    if key in _ALIGNED:                       # same file already heard: reuse (problems too)
        cuts, sil, end, probs = _ALIGNED[key]
        if end is not None:
            END[audio] = end
        SYNC_PROBLEMS.extend(probs)
        return cuts, sil
    before = len(SYNC_PROBLEMS)
    cuts, sil = _align(texts, audio)
    _ALIGNED[key] = (cuts, sil, END.get(audio), SYNC_PROBLEMS[before:])
    return cuts, sil


def _align(texts, audio):
    import difflib, re as _re
    from faster_whisper import WhisperModel
    if not _WHISPER:
        _WHISPER.append(WhisperModel(os.environ.get("WHISPER_MODEL", "medium"), device="cpu", compute_type="int8"))
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    segs, _ = _WHISPER[0].transcribe(pcm, language="ur", word_timestamps=True, beam_size=5, vad_filter=False)
    tr, tt = [], []            # transcript letters and (start, end) of the word each letter is in
    for sg in segs:
        print(f"HEARD {os.path.basename(audio)} {sg.start:6.1f}-{sg.end:6.1f} {sg.text.strip()}", flush=True)
        for w in sg.words or []:
            n = _norm(w.word); tr.append(n); tt += [(w.start, w.end)] * len(n)
    tr = "".join(tr)
    norm = [_norm(t) for t in texts]; sc = "".join(norm)
    starts, acc = [], 0
    for n in norm:
        starts.append(acc); acc += len(n)
    m = [None] * len(sc)                      # script letter -> transcript letter
    for a, b, size in difflib.SequenceMatcher(None, sc, tr, autojunk=False).get_matching_blocks():
        for k in range(size):
            m[a + k] = b + k
    L = M.dur(audio)
    err = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=noise=-35dB:d=0.25", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in _re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in _re.findall(r"silence_end: ([\d.]+)", err)]
    sil = [((a + b) / 2, b - a) for a, b in zip(st, en) if 0.3 < (a + b) / 2 < L - 0.3]
    name = os.path.basename(audio)
    for i, n in enumerate(norm):              # every line must really be spoken
        cov = sum(1 for k in range(starts[i], starts[i] + len(n)) if m[k] is not None) / max(1, len(n))
        if cov < 0.55:
            SYNC_PROBLEMS.append(f"{name} beat {i + 1}: only {cov:.0%} of the line heard (missing/garbled voice?)")
    cuts = []
    for i in range(1, len(texts)):
        p = starts[i]
        nxt = next((m[k] for k in range(p, min(p + 25, len(sc))) if m[k] is not None), None)
        prv = next((m[k] for k in range(p - 1, max(p - 26, -1), -1) if m[k] is not None), None)
        if nxt is None or prv is None:
            SYNC_PROBLEMS.append(f"{name} beat {i + 1}: start not found in the voice")
            cuts.append(None); continue
        a_end, b_start = tt[prv][1], tt[nxt][0]
        if b_start < a_end:
            b_start = a_end
        inside = [s for s in sil if a_end - 0.35 <= s[0] <= b_start + 0.35]
        c = max(inside, key=lambda s: s[1])[0] if inside else (a_end + b_start) / 2
        if cuts and cuts[-1] is not None and c <= cuts[-1] + 0.5:
            SYNC_PROBLEMS.append(f"{name} beat {i + 1}: cut not after the previous one")
        cuts.append(c)
    last = next((m[k] for k in range(len(sc) - 1, max(len(sc) - 40, -1), -1) if m[k] is not None), None)
    if last is None:
        SYNC_PROBLEMS.append(f"{name}: end of the last line not found in the voice")
    else:
        END[audio] = min(L, tt[last][1] + 0.7)            # drop trailing silence / extra babble after the script
        extra = len(tr) - 1 - last
        if extra > 12:
            print(f"{name}: {extra} extra letters spoken after the script end were cut off", flush=True)
    if None in cuts:                          # keep the build going for the report; it stops later
        fb, _ = find_cuts(texts, audio)
        cuts = [c if c is not None else fb[k] for k, c in enumerate(cuts)]
    return cuts, sil


def heard_problems(texts, audio):
    """Listen to one voice part: returns the lines that are missing or garbled (empty list = complete)."""
    before = len(SYNC_PROBLEMS)
    align_cuts(texts, audio)
    bad = SYNC_PROBLEMS[before:]
    del SYNC_PROBLEMS[before:]
    return bad


def sync_report(parts):
    """Print every beat's time and stop the build if any line is missing, out of order or paced oddly
    (picture would not match the narration). Nothing is sent to Telegram then."""
    import statistics
    rows, n = [], 0
    for f, texts in zip(parts, GROUPS):
        c = CUTS[f]
        for i, t in enumerate(texts):
            n += 1; d = c[i + 1] - c[i]; rows.append((n, f, c[i], d, len(_norm(t)), i == len(texts) - 1))
    med = statistics.median(d / max(1, k) for _, _, _, d, k, _ in rows)
    for n, f, a, d, k, last in rows:
        r = d / max(1, k) / med
        flag = ""
        if r > (2.6 if last else 1.9) or r < 0.5:
            flag = "  <-- PACE"; SYNC_PROBLEMS.append(f"beat {n}: {d:.1f}s for {k} letters ({r:.1f}x normal pace)")
        print(f"SYNC beat {n:2d} start {a:6.1f}s  {d:5.1f}s  {k:4d} letters  {r:4.2f}x{flag}", flush=True)
    if SYNC_PROBLEMS:
        print("SYNC CHECK FAILED:", *SYNC_PROBLEMS, sep="\n  ", flush=True)
        raise SystemExit("SYNC CHECK FAILED: pictures would not match the narration. Not sent.")
    print("SYNC CHECK OK: every beat starts exactly where its line is spoken", flush=True)


def tighten(audio, texts):
    """Shorten the long marker pause between beats to a natural GAP and level the loudness,
    so every part flows and sounds the same. Remembers where each beat now starts."""
    cuts, sil = align_cuts(texts, audio)
    dmap = {round(c, 3): d for c, d in sil}
    rem = []                                   # (a, b) stretches of silence to take out
    for c in cuts:
        d = dmap.get(round(c, 3), 0.0)
        if d > GAP:
            rem.append((c - d / 2 + GAP / 2, c + d / 2 - GAP / 2))     # remove the middle of the pause
    L = END.get(audio, M.dur(audio))
    det = subprocess.run(["ffmpeg", "-v", "info", "-i", audio, "-af", f"silencedetect=n=-40dB:d={INNER_MAX}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    import re as _re
    starts = [float(x) for x in _re.findall(r"silence_start: ([0-9.]+)", det)]
    ends = [float(x) for x in _re.findall(r"silence_end: ([0-9.]+)", det)]
    for a, b in zip(starts, ends):               # long pauses inside a beat: keep only INNER_KEEP
        if b > L or any(not (b <= ra or a >= rb) for ra, rb in rem) or any(a < c < b for c in cuts):
            continue
        rem.append((a + INNER_KEEP / 2, b - INNER_KEEP / 2))
    rem.sort()
    keep, t0 = [], 0.0
    for a, b in rem:
        if a > t0:
            keep.append((t0, a))
        t0 = max(t0, b)
    keep.append((t0, L))
    def moved(x):                               # where a time ends up after the cuts
        return x - sum(min(b, x) - a for a, b in rem if a < x)
    new_cuts = [moved(c) for c in cuts]
    pos = sum(b - a for a, b in keep)
    if rem:
        print(f"pauses shortened: {len(rem)}, {sum(b - a for a, b in rem):.1f}s taken out", flush=True)
    import numpy as np      # cut the samples ourselves (ffmpeg aselect did not shorten on the CI runner)
    SR = 24000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.int16)
    cut = np.concatenate([pcm[int(a * SR):int(b * SR)] for a, b in keep])
    out = audio.replace(".wav", "_tight.wav"); tmp = out + ".raw"
    cut.tofile(tmp)
    M.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", tmp,
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=24000", out])
    os.remove(tmp)
    L2 = M.dur(out)
    if abs(L2 - pos) > 0.3:
        SYNC_PROBLEMS.append(f"{os.path.basename(audio)}: tightened voice is {L2:.1f}s, expected {pos:.1f}s")
    CUTS[out] = [0.0] + [min(x, L2) for x in new_cuts] + [L2]
    print("beats in part:", [round(float(x), 1) for x in CUTS[out]], flush=True)
    return out


def beat_times(texts, audio):
    c = CUTS.get(audio)
    if not c or len(c) != len(texts) + 1:
        cuts, _ = find_cuts(texts, audio); c = [0.0] + cuts + [M.dur(audio)]
    return [(c[i], c[i + 1]) for i in range(len(texts))]


def write_ass(entries, path):
    """Same subtitles, but the Surah card text is large dark ink on the parchment."""
    M._write_ass_orig(entries, path)
    t = open(path, encoding="utf-8").read()
    t = t.replace("Style: Quran,Noto Naskh Arabic,72,&H00C8F0FF,&H00C8F0FF,&H00101010,&H00000000,1,0,0,0,100,100,0,0,1,4,2,",
                  "Style: Quran,Noto Naskh Arabic,92,&H001A2433,&H001A2433,&H00C8E0EC,&H00000000,1,0,0,0,100,100,0,0,1,2,0,")
    open(path, "w", encoding="utf-8").write(t)


def main(ep_path):
    name = os.path.splitext(os.path.basename(ep_path))[0]
    mp = json.load(open(os.path.join(HERE, f"{name}_map.json")))
    assets = os.path.join(HERE, "assets", name); os.makedirs(assets, exist_ok=True)
    ep = json.load(open(ep_path, encoding="utf-8"))
    beats = [b for s in ep["scenes"] for b in s["beats"]]
    for i, b in enumerate(beats):          # put the chosen library file where make_long.py looks for it
        src = mp.get(str(i + 1)); crop = None
        if not src or b["visual"]["type"] == "map":
            continue
        if isinstance(src, dict):
            src, crop = src["src"], src.get("crop")
        src = os.path.join(ROOT, src); ext = "mp4" if src.endswith(".mp4") else "jpg"
        b["visual"]["type"] = "stock" if ext == "mp4" else "ai"
        dst = os.path.join(assets, f"b{i:02d}.{ext}")
        if ext == "jpg":
            from PIL import Image
            im = Image.open(src).convert("RGB")
            if crop:
                w, h = im.size; x, y, cw, ch = crop
                im = im.crop((int(x * w), int(y * h), int((x + cw) * w), int((y + ch) * h)))
            im.save(dst, quality=94)
        else:
            subprocess.run(["cp", src, dst], check=True)
    os.makedirs(M.OUT, exist_ok=True); tmp = os.path.join(M.OUT, os.path.basename(ep_path))
    json.dump(ep, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
    M._shot_from_clip_orig = M.shot_from_clip
    M.shot_from_image, M.shot_from_clip = shot_from_image, shot_from_clip
    M.tts = tts_charon_only; M.beat_times = beat_times
    groups, cur = [], []                 # same grouping as make_long.main
    sc = [si for si, s_ in enumerate(ep["scenes"]) for _ in s_["beats"]]
    for i, b in enumerate(beats):
        cur.append(i)
        if sum(len(beats[k]["text"]) for k in cur) > PART_CHARS and (i + 1 == len(beats) or sc[i + 1] != sc[i]):
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    GROUPS[:] = [[beats[k]["text"] for k in g] for g in groups]
    if os.environ.get("VOICE_ONLY") == "1":    # make + save the whole Charon voice now, pictures can come later
        os.makedirs(M.OUT, exist_ok=True)
        tts_charon_only(None)
        print("VOICE READY: all", len(GROUPS), "parts saved in long/voice_cache", flush=True)
        return 0
    M._write_ass_orig = M.write_ass; M.write_ass = write_ass
    sys.argv += ["--force"]
    return M.main(tmp)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
