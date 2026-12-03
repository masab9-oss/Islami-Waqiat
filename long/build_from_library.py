#!/usr/bin/env python3
"""Build a long episode from Masab's own Flow pictures/clips in library/clips.

long/<ep>_map.json says which library file goes on which beat (1-based beat numbers).
Stills get a slow, eased camera move (zoom / pan), soft drifting sand-dust, paper grain and
a vignette, so they feel alive in the matte ink style. Clips are used without their audio.
Voice (Gemini Charon), subtitles, map, Surah card, nasheed and logo come from make_long.py.
"""
import json, math, os, random, subprocess, sys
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
PAUSE = ("Keep exactly the same voice, pitch and warmth from the first line to the last. "
         "Between paragraphs, take a clear, calm pause of about two seconds before continuing. ")
CONTEXT = (" This is a respectful Islamic history (Seerah) narration for a family YouTube channel, based on authentic hadith. "
           "Only read the following Urdu text aloud, exactly as written, as audio.")   # not part of the cache key
GAP = 0.45     # natural gap kept between beats after the long marker pauses are shortened
DEAD_KEYS = set()   # (model, key) pairs that hit today's free limit (429) in this run
MAX_REQ = int(os.environ.get("MAX_VOICE_REQUESTS", "4"))   # hard cap per run, so a key's free limit is never burned
VIA = []            # parts made with Charon on a fallback model
USED = [0]          # Gemini voice requests sent in this run
CUTS = {}      # audio file -> beat boundaries found before shortening
EDGE = []      # lines voiced by the Microsoft fallback (told in review)
BAD = []       # beats whose timing looks wrong (checked before the video goes to Telegram)
KNOWN = {}     # audio we joined beat by beat -> exact beat boundaries
JOINS = {}     # audio made of two halves -> (texts_a, file_a, texts_b, file_b)
GROUPS = []   # beat texts of each voice part, filled in main()


CACHE = os.path.join(HERE, "voice_cache")   # saved Charon parts, reused on every rebuild (no Gemini call)


def _keys():
    """GEMINI_KEY first; GEMINI_KEY_2 (another Google account, same Charon voice) only if that secret is set."""
    ks = [os.environ.get("GEMINI_KEY", "").strip(), os.environ.get("GEMINI_KEY_2", "").strip()]
    if os.environ.get("SHORTS_DONE") == "1":      # the Shorts key only after today's Shorts are already made
        ks.append(os.environ.get("GEMINI_KEY_3", "").strip())
    return [k for k in ks if k]


def _cache_path(text, model):
    import hashlib
    import gemini_tts
    h = hashlib.sha1(("|".join([model, "Charon", gemini_tts.STYLE, PAUSE, text])).encode("utf-8")).hexdigest()[:16]
    return os.path.join(CACHE, f"{h}.flac")


def _length_ok(audio, text):
    """Charon reads about 12 Urdu characters a second. Far longer audio means Gemini added long
    silence or mumbling; far shorter means it skipped lines. Such a part is never used."""
    d, want = M.dur(audio), len(text) / 12.0
    ok = 0.6 * want - 3 < d < 1.35 * want + 6
    if not ok:
        print(f"voice part rejected: {d:.0f}s for text that needs about {want:.0f}s", flush=True)
    return ok


FALLBACK_MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]   # same Charon voice, own free limits (approved by Masab)


def _speak_one(text, path, model):
    """Charon on the main model; if that model refuses the text or its free limit is used up on every key,
    the same Charon voice on the newer models (each has its own free limit). The audio is saved under the
    main model's name (with a .via note), so every later rebuild reuses it with no request."""
    import base64, time, urllib.request
    import gemini_tts
    cp = _cache_path(text, model)
    if os.path.exists(cp):
        if _length_ok(cp, text):
            M.run(["ffmpeg", "-y", "-v", "error", "-i", cp, path]); print("voice part from cache", os.path.basename(cp), flush=True)
            return True
        os.remove(cp)     # a broken part was saved earlier: make it again
    body = {"contents": [{"parts": [{"text": gemini_tts.STYLE.replace("\n\n", " ") + PAUSE + CONTEXT + "\n\n" + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}}},
            "safetySettings": [{"category": c, "threshold": "BLOCK_NONE"} for c in
                               ("HARM_CATEGORY_HARASSMENT", "HARM_CATEGORY_HATE_SPEECH",
                                "HARM_CATEGORY_SEXUALLY_EXPLICIT", "HARM_CATEGORY_DANGEROUS_CONTENT")]}
    chain = [model] + [m for m in FALLBACK_MODELS if m != model]
    if os.path.exists(cp + ".blocked"):
        chain = [m for m in chain if m != model]      # the main model refused this text before: don't ask it again
    for m in chain:
        broken = 0
        for attempt in range(2):
            live = [k for k in _keys() if (m, k) not in DEAD_KEYS]
            if not live:
                break
            refused = False
            for key in live:
                if USED[0] >= MAX_REQ:
                    raise SystemExit(f"Stopped on purpose: {USED[0]} Gemini voice requests used (cap {MAX_REQ}). Parts made are saved.")
                USED[0] += 1
                try:
                    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}",
                                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
                    r = json.loads(urllib.request.urlopen(req, timeout=240).read())
                    c0 = (r.get("candidates") or [{}])[0]
                    if "content" not in c0:     # refused: the same model won't change its mind, try the next model
                        print("charon", m, "no audio:", c0.get("finishReason"), json.dumps(r.get("promptFeedback", ""))[:150], flush=True)
                        if m == model:
                            os.makedirs(CACHE, exist_ok=True); open(cp + ".blocked", "w").write("refused\n")
                        refused = True
                        break
                    pcm = base64.b64decode(c0["content"]["parts"][0]["inlineData"]["data"])
                    if len(pcm) > 48000:
                        open(path + ".pcm", "wb").write(pcm)
                        M.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", path + ".pcm", path])
                        os.remove(path + ".pcm")
                        if not _length_ok(path, text):
                            broken += 1
                            if broken >= 2:
                                refused = True; break      # twice broken on this model: next model
                            continue      # broken audio: ask again, never save it
                        os.makedirs(CACHE, exist_ok=True)
                        M.run(["ffmpeg", "-y", "-v", "error", "-i", path, cp])      # keep it for next time
                        if m != model:
                            open(cp + ".via", "w").write(m + "\n"); VIA.append(m)
                            print("voice part made with Charon on", m, flush=True)
                        return True
                except Exception as e:  # noqa: BLE001
                    print("charon", m, "key", _keys().index(key) + 1, str(e)[:120], flush=True)
                    if "429" in str(e):
                        DEAD_KEYS.add((m, key))     # today's free limit of this key on this model is used up
            if refused:
                break
            if [k for k in _keys() if (m, k) not in DEAD_KEYS]:
                time.sleep(20)
    if all((m, k) in DEAD_KEYS for m in chain for k in _keys()):
        raise SystemExit(f"Gemini Charon voice: today's free limit is used up on every key and model ({USED[0]} requests this run). "
                         "Parts made so far are saved.")
    if len(text) > 0:
        os.makedirs(CACHE, exist_ok=True); open(cp + ".blocked", "w").write("refused on every model\n")
    return "blocked"


def _join(a, b, path):
    M.run(["ffmpeg", "-y", "-v", "error", "-i", a, "-f", "lavfi", "-t", "2", "-i", "anullsrc=r=24000:cl=mono", "-i", b,
           "-filter_complex", "[0:a]aresample=24000,aformat=channel_layouts=mono[x];[2:a]aresample=24000,aformat=channel_layouts=mono[y];"
           "[x][1:a][y]concat=n=3:v=0:a=1", path])


def _edge_one(text, path, model):
    """Last resort for ONE line Gemini refuses again and again: free Microsoft Urdu male voice (no limit),
    slowed a little and levelled like Charon, so the episode never stops. Saved, so it is made only once,
    and reported in the log so the line is checked in review."""
    import asyncio, edge_tts
    mp3 = path + ".edge.mp3"
    try:
        asyncio.run(edge_tts.Communicate(text, "ur-PK-AsadNeural", rate="-8%", pitch="-4Hz").save(mp3))
        M.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-af", "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=24000",
               "-ac", "1", path]); os.remove(mp3)
    except Exception as e:  # noqa: BLE001
        print("edge voice failed too:", str(e)[:120], flush=True); return False
    cp = _cache_path(text, model); os.makedirs(CACHE, exist_ok=True)
    M.run(["ffmpeg", "-y", "-v", "error", "-i", path, cp]); open(cp + ".edge", "w").write(text + "\n")
    EDGE.append(text[:40]); print("EDGE VOICE used for one refused line:", text[:60], flush=True)
    return True


def _edge_texts(texts, path, model):
    """Several beats in the Microsoft voice: each beat made on its own, joined with a 1 s pause,
    so every beat boundary is known exactly (no guessing)."""
    parts, cuts, pos = [], [], 0.0
    for i, x in enumerate(texts):
        q = f"{path}.e{i}.wav"
        cp = _cache_path(x, model)
        if os.path.exists(cp + ".edge") and os.path.exists(cp):
            M.run(["ffmpeg", "-y", "-v", "error", "-i", cp, q])
        elif not _edge_one(x, q, model):
            return False
        parts.append(q); pos += M.dur(q)
        if i < len(texts) - 1:
            cuts.append(pos + 0.5); pos += 1.0
    ins, fl = [], []
    for i, q in enumerate(parts):
        ins += ["-i", q]; fl.append(f"[{2 * i}:a]aresample=24000,aformat=channel_layouts=mono[a{i}]")
        if i < len(parts) - 1:
            ins += ["-f", "lavfi", "-t", "1", "-i", "anullsrc=r=24000:cl=mono"]
    seq = "".join(f"[a{i}]" + (f"[{2 * i + 1}:a]" if i < len(parts) - 1 else "") for i in range(len(parts)))
    M.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl) + f";{seq}concat=n={2 * len(parts) - 1}:v=0:a=1", path])
    KNOWN[path] = cuts
    return True


def _speak_texts(texts, path, model):
    if os.environ.get("EDGE_FOR_MISSING") == "1":     # no Gemini voice requests at all: saved Charon parts + Microsoft for the rest
        def any_saved(ts):
            if os.path.exists(_cache_path("\n\n".join(ts), model)): return True
            return len(ts) > 1 and (any_saved(ts[:len(ts) // 2]) or any_saved(ts[len(ts) // 2:]))
        cp = _cache_path("\n\n".join(texts), model)
        if os.path.exists(cp):
            return _speak_one("\n\n".join(texts), path, model)
        if len(texts) > 1 and any_saved(texts):
            h = len(texts) // 2; a, b = path + ".a.wav", path + ".b.wav"
            if _speak_texts(texts[:h], a, model) is not True or _speak_texts(texts[h:], b, model) is not True:
                return False
            _join(a, b, path); JOINS[path] = (texts[:h], a, texts[h:], b); return True
        return _edge_texts(texts, path, model)
    """Speak a group of beats; if Gemini gives no audio for the whole group, split it in halves (a pause
    between them, like between beats), so one unlucky sentence can't stop the episode."""
    def saved(ts):     # this text, or its halves, already in the voice cache
        if os.path.exists(_cache_path("\n\n".join(ts), model)): return True
        return len(ts) > 1 and saved(ts[:len(ts) // 2]) and saved(ts[len(ts) // 2:])
    whole = os.path.exists(_cache_path("\n\n".join(texts), model))
    if not whole and os.path.exists(_cache_path("\n\n".join(texts), model) + ".blocked") and len(texts) > 1:
        print("voice: this part was refused before, making it in halves", flush=True); whole, saved = False, (lambda ts: True)
    r = _speak_one("\n\n".join(texts), path, model) if whole or not saved(texts) else "blocked"
    if r != "blocked":
        return r
    if len(texts) == 1:
        print("charon: no audio for this beat:", texts[0][:80], flush=True)
        return _edge_one(texts[0], path, model)
    h = len(texts) // 2; a, b = path + ".a.wav", path + ".b.wav"
    ok_b = _speak_texts(texts[h:], b, model)     # later half first: a refused first line must not block the rest
    if _speak_texts(texts[:h], a, model) is not True or ok_b is not True:
        return False
    _join(a, b, path)
    JOINS[path] = (texts[:h], a, texts[h:], b)     # the join point is a known beat boundary
    return True


def tts_charon_only(groups_text):
    """Only Gemini Charon, and ONE model for every part (so the voice never changes): the model that
    already has the most saved parts. No second model is tried (that would re-make every part)."""
    def n_saved(m, ts=None):     # saved parts and halves for this model
        if ts is None:
            return sum(n_saved(m, t) for t in GROUPS)
        if os.path.exists(_cache_path("\n\n".join(ts), m)):
            return len(ts)
        return n_saved(m, ts[:len(ts) // 2]) + n_saved(m, ts[len(ts) // 2:]) if len(ts) > 1 else 0
    model = max(CHARON_MODELS, key=n_saved)
    files = []
    for g, texts in enumerate(GROUPS):
        p = os.path.join(M.OUT, f"voice{g}.wav")
        if _speak_texts(texts, p, model) is not True:
            raise SystemExit(f"Gemini Charon voice failed on part {g + 1} ({USED[0]} requests this run); parts made so far are saved.")
        files.append(p)
    print("voice: Gemini Charon", model, "for all", len(files), "parts;", USED[0], "new Gemini voice requests", flush=True)
    return [tighten(f, texts) for f, texts in zip(files, GROUPS)]


_LM = []


def _listen_models():
    """Flash models this key can use today (asked from Google, so retired names are never tried)."""
    import urllib.request
    if _LM:
        return _LM
    names = []
    for key in _keys():
        try:
            r = json.loads(urllib.request.urlopen(
                f"https://generativelanguage.googleapis.com/v1beta/models?pageSize=200&key={key}", timeout=60).read())
            for m in r.get("models", []):
                n = m["name"].split("/")[-1]
                if ("flash" in n and "generateContent" in m.get("supportedGenerationMethods", [])
                        and not any(x in n for x in ("tts", "image", "live", "audio", "embed", "thinking", "exp"))):
                    names.append(n)
            break
        except Exception as e:  # noqa: BLE001
            print("listen: model list failed", str(e)[:100], flush=True)
    names = sorted(set(names), key=lambda n: ("lite" in n, "preview" in n, "latest" not in n, n))
    _LM[:] = (names or ["gemini-flash-latest", "gemini-flash-lite-latest"])[:4]
    print("listen models:", _LM, flush=True)
    return _LM


def _gemini_starts(texts, audio):
    """Ask Gemini (listening model, not the voice model) at which second each paragraph starts."""
    import base64, re as _re, urllib.request
    if len(texts) < 2:
        return None
    L = M.dur(audio); mp3 = audio + ".listen.mp3"
    M.run(["ffmpeg", "-y", "-v", "error", "-i", audio, "-ac", "1", "-b:a", "48k", mp3])
    data = base64.b64encode(open(mp3, "rb").read()).decode(); os.remove(mp3)
    q = ("This audio is an Urdu narrator reading the numbered paragraphs below, in this order. For EVERY paragraph, "
         "give the time in seconds (one decimal) where its first word starts being spoken. Reply with only a JSON list of "
         f"{len(texts)} numbers, first one about 0. If a paragraph is NOT spoken in the audio at all, put null for it.\n\n" + "\n".join(f"{i + 1}. {x}" for i, x in enumerate(texts)))
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/mp3", "data": data}}, {"text": q}]}],
            "generationConfig": {"temperature": 0}}
    for model in _listen_models():
        for key in _keys():
            try:
                req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
                r = json.loads(urllib.request.urlopen(req, timeout=180).read())
                s = "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"])
                raw = json.loads(_re.search(r"\[.*\]", s, _re.S).group(0))
                if len(raw) == len(texts) and any(x is None for x in raw):
                    for x, tx in zip(raw, texts):
                        if x is None:
                            BAD.append("awaaz mein yeh line nahi: " + tx[:40])
                    print("listen", model, "says some lines are not spoken:", raw, flush=True)
                    return None
                v = [float(x) for x in raw]
                if len(v) == len(texts) and all(b > a for a, b in zip(v, v[1:])) and v[-1] < L:
                    print("beat starts heard by", model, [round(x, 1) for x in v], flush=True)
                    return v[1:]
                print("listen", model, "answer did not fit:", s[:120], flush=True)
            except Exception as e:  # noqa: BLE001
                print("listen", model, str(e)[:120], flush=True)
                if "503" in str(e):
                    import time; time.sleep(8)
    return None


def find_cuts(texts, audio):
    """Cut the part at the real pauses between beats: pick len(texts)-1 silences, in order,
    that are long and close to where the text length says the beat should end."""
    import re as _re
    if audio in KNOWN:     # Microsoft beats joined by us: boundaries are exact
        return list(KNOWN[audio]), [(c, 1.0) for c in KNOWN[audio]]
    if audio in JOINS:     # find cuts inside each half on its own; the join itself is a sure cut
        ta, fa, tb, fb = JOINS[audio]
        ca, sa = find_cuts(ta, fa); cb, sb = find_cuts(tb, fb); La = M.dur(fa)
        mid = La + 1.0
        return (ca + [mid] + [c + La + 2.0 for c in cb],
                sa + [(mid, 2.0)] + [(c + La + 2.0, d) for c, d in sb])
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
    heard = _gemini_starts(texts, audio); w = 0.25
    if heard:
        est, w = [h - 0.4 for h in heard], 1.5     # the pause sits just before the heard start; trust it strongly
    m = len(sil)
    if m < n:
        cuts = est
    else:   # dynamic programming: best increasing choice of n silences
        NEG = -1e9
        best = [[NEG] * m for _ in range(n)]; prev = [[-1] * m for _ in range(n)]
        sc = lambda k, j: sil[j][1] * 2.0 - w * abs(sil[j][0] - est[k])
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


def tighten(audio, texts):
    """Shorten the long marker pause between beats to a natural GAP and level the loudness,
    so every part flows and sounds the same. Remembers where each beat now starts."""
    cuts, sil = find_cuts(texts, audio)
    dmap = {round(c, 3): d for c, d in sil}
    keep, t0, new_cuts, pos = [], 0.0, [], 0.0
    for c in cuts:
        d = dmap.get(round(c, 3), 0.0)
        if d > GAP:
            cut_a, cut_b = c - d / 2 + GAP / 2, c + d / 2 - GAP / 2     # remove the middle of the pause
        else:
            cut_a = cut_b = c
        keep.append((t0, cut_a)); pos += cut_a - t0
        new_cuts.append(pos); t0 = cut_b
    L = M.dur(audio); keep.append((t0, L)); pos += L - t0
    # cut the pauses in Python (exact, same on every ffmpeg version; aselect silently kept everything on the runner)
    import wave
    raw = audio + ".raw.wav"; cut = audio + ".cut.wav"; out = audio.replace(".wav", "_tight.wav")
    M.run(["ffmpeg", "-y", "-v", "error", "-i", audio, "-ac", "1", "-ar", "24000", "-sample_fmt", "s16", raw])
    w = wave.open(raw, "rb"); sr = w.getframerate(); pcm = w.readframes(w.getnframes()); w.close()
    kept = b"".join(pcm[int(a * sr) * 2:int(b * sr) * 2] for a, b in keep)
    w = wave.open(cut, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(kept); w.close()
    M.run(["ffmpeg", "-y", "-v", "error", "-i", cut, "-af", "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=24000", "-ar", "24000", out])
    os.remove(raw); os.remove(cut)
    want = sum(b - a for a, b in keep)
    if abs(M.dur(out) - want) > 0.3:
        raise SystemExit(f"pause cutting went wrong: {M.dur(out):.1f}s instead of {want:.1f}s")
    L2 = M.dur(out); CUTS[out] = [0.0] + [min(x, L2) for x in new_cuts] + [L2]
    print("beats in part:", [round(x, 1) for x in CUTS[out]], flush=True)
    for k, x in enumerate(texts):
        a, b = CUTS[out][k], CUTS[out][k + 1]
        r = 12 * (b - a) / max(1, len(x))
        print(f"BEAT {a:6.1f}-{b:6.1f} ({b - a:4.1f}s, {len(x)} chars, {r:.2f}) {x[:50]}", flush=True)
        if not 0.55 < r < 1.9:      # picture would show too short / too long for its line: timing is not trustworthy
            BAD.append(f"{b - a:.1f}s: {x[:40]}")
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
        if sum(len(beats[k]["text"]) for k in cur) > 1300 and (i + 1 == len(beats) or sc[i + 1] != sc[i]):
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    GROUPS[:] = [[beats[k]["text"] for k in g] for g in groups]
    M._write_ass_orig = M.write_ass; M.write_ass = write_ass
    sys.argv += ["--force"]
    rc = M.main(tmp)
    if BAD:
        open(os.path.join(M.OUT, "timing_bad.txt"), "w", encoding="utf-8").write(
            f"{len(BAD)} beat(s) ki timing line se nahi milti:\n" + "\n".join(BAD[:8]))
        print("TIMING CHECK FAILED:", len(BAD), "beats", flush=True)
    else:
        print("TIMING CHECK OK: every beat fits its line", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
