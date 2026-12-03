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
GAP = 0.45     # natural gap kept between beats after the long marker pauses are shortened
CUTS = {}      # audio file -> beat boundaries found before shortening
GROUPS = []   # beat texts of each voice part, filled in main()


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
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}}},
            "safetySettings": [{"category": c, "threshold": "BLOCK_NONE"} for c in
                               ("HARM_CATEGORY_HARASSMENT", "HARM_CATEGORY_HATE_SPEECH",
                                "HARM_CATEGORY_SEXUALLY_EXPLICIT", "HARM_CATEGORY_DANGEROUS_CONTENT")]}
    for attempt in range(3):
        for key in _keys():
            try:
                req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
                r = json.loads(urllib.request.urlopen(req, timeout=240).read())
                c0 = (r.get("candidates") or [{}])[0]
                if "content" not in c0:     # answered, but no audio (filter / model refused): retrying the same text won't help
                    print("charon", model, "no audio:", c0.get("finishReason"), json.dumps(r.get("promptFeedback", ""))[:150], flush=True)
                    return "blocked"
                pcm = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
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


def _speak_texts(texts, path, model):
    """Speak a group of beats; if Gemini gives no audio for the whole group, split it in halves (a pause
    between them, like between beats), so one unlucky sentence can't stop the episode."""
    def saved(ts):     # this text, or its halves, already in the voice cache
        if os.path.exists(_cache_path("\n\n".join(ts), model)): return True
        return len(ts) > 1 and saved(ts[:len(ts) // 2]) and saved(ts[len(ts) // 2:])
    whole = os.path.exists(_cache_path("\n\n".join(texts), model))
    r = _speak_one("\n\n".join(texts), path, model) if whole or not saved(texts) else "blocked"
    if r != "blocked":
        return r
    if len(texts) == 1:
        print("charon: no audio for this beat:", texts[0][:80], flush=True); return False
    h = len(texts) // 2; a, b = path + ".a.wav", path + ".b.wav"
    if _speak_texts(texts[:h], a, model) is not True or _speak_texts(texts[h:], b, model) is not True:
        return False
    M.run(["ffmpeg", "-y", "-v", "error", "-i", a, "-f", "lavfi", "-t", "2", "-i", "anullsrc=r=24000:cl=mono", "-i", b,
           "-filter_complex", "[0:a]aresample=24000,aformat=channel_layouts=mono[x];[2:a]aresample=24000,aformat=channel_layouts=mono[y];"
           "[x][1:a][y]concat=n=3:v=0:a=1", path])
    return True


def tts_charon_only(groups_text):
    """Only Gemini Charon, and the SAME model for every part (so the voice never changes).
    A model that already has saved parts is tried first, so rebuilds cost no Gemini calls."""
    order = sorted(CHARON_MODELS, key=lambda m: -sum(os.path.exists(_cache_path("\n\n".join(t), m)) for t in GROUPS))
    for model in order:
        files = []
        for g, texts in enumerate(GROUPS):
            p = os.path.join(M.OUT, f"voice{g}.wav")
            if _speak_texts(texts, p, model) is not True:
                print(f"model {model} failed on part {g + 1}; trying all parts with the next model", flush=True); break
            files.append(p)
        else:
            print("voice: Gemini Charon", model, "for all", len(files), "parts", flush=True)
            return [tighten(f, texts) for f, texts in zip(files, GROUPS)]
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
    sel = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in keep)
    out = audio.replace(".wav", "_tight.wav")
    M.run(["ffmpeg", "-y", "-v", "error", "-i", audio, "-af",
           f"aselect='{sel}',asetpts=N/SR/TB,loudnorm=I=-16:TP=-1.5:LRA=7,aresample=24000", out])
    L2 = M.dur(out); CUTS[out] = [0.0] + [min(x, L2) for x in new_cuts] + [L2]
    print("beats in part:", [round(x, 1) for x in CUTS[out]], flush=True)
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
    return M.main(tmp)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
