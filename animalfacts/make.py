#!/usr/bin/env python3
"""Funny English animal-facts Short (US/Europe audience), fully automatic on GitHub.

Facts: facts.json (checked, written by Claude). Voice: Gemini TTS (playful), fallback Microsoft edge-tts.
Video: free, copyright-safe stock clips from Pixabay (PIXABAY_KEY) and Pexels (PEXELS_KEY, optional),
big bold English captions. Channel name/handle: channel.json.
Output in ./out: video.mp4 + meta.json
Run: python make.py [n]
"""
import asyncio, json, os, random, re, subprocess, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
USED = os.path.join(HERE, "used.json")
FACTS = json.load(open(os.path.join(HERE, "facts.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(HERE, "channel.json"), encoding="utf-8"))
W, H = 1080, 1920
FONT = "Noto Sans"
UA = {"User-Agent": "AnimalFactsShorts/1.0"}
EDGE_VOICE = "en-US-GuyNeural"
STYLE = ("Read this like a funny, upbeat YouTube Shorts narrator with great comedic timing: energetic, "
         "playful, a little sarcastic, quick pace, tiny dramatic pauses before punchlines, clear American "
         "English. Read the last line with a smile.\n\n")


def pick(force):
    if force is not None:
        return next(f for f in FACTS if f["n"] == force)
    used = json.load(open(USED)) if os.path.exists(USED) else []
    left = [f for f in FACTS if f["n"] not in used]
    if not left:
        sys.exit("All animal facts used: add new ones to facts.json")
    f = left[0]
    json.dump(used + [f["n"]], open(USED, "w"))
    return f


async def _edge(text, path):
    import edge_tts
    await edge_tts.Communicate(text, EDGE_VOICE, rate="+8%").save(path)


def voice(text, path):
    sys.path.insert(0, os.path.dirname(HERE))
    from gemini_tts import speak
    if os.environ.get("GEMINI_VOICE") and speak(text, path, style=STYLE):
        return
    for attempt in range(4):
        try:
            asyncio.run(_edge(text, path))
            if os.path.getsize(path) > 10000:
                print("voice: edge", EDGE_VOICE)
                return
        except Exception as e:  # noqa: BLE001
            print("voice failed, retrying:", e)
        time.sleep(15 * (attempt + 1))
    raise SystemExit("could not make the voice")


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]).decode().strip())


def ts(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def chunks(script):
    out = []
    for sent in re.split(r"(?<=[.!?])\s+", script.strip()):
        words, cur = sent.split(), []
        for w in words:
            cur.append(w)
            if len(cur) >= 3 or w.endswith((",", ";", ":")):
                out.append(" ".join(cur))
                cur = []
        if cur:
            if len(cur) == 1 and out and len(out[-1].split()) < 4:
                out[-1] += " " + cur[0]
            else:
                out.append(" ".join(cur))
    return out


def write_ass(title, script, total, path):
    lines = chunks(script)
    weights = [len(x) + 4 + (8 if x.endswith((".", "!", "?")) else 0) for x in lines]
    scale = (total - 0.6) / sum(weights)
    brand = CH.get("handle") or CH.get("name", "")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{FONT},104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1
Style: Hook,{FONT},96,&H0000E5FF,&H0000E5FF,&H00000000,&HC8000000,1,0,0,0,100,100,0,0,1,8,3,8,60,60,260,1
Style: Brand,{FONT},44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,2,0,1,3,1,2,70,70,170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{ts(0)},{ts(total)},Brand,,0,0,0,,{brand}
Dialogue: 2,{ts(0)},{ts(3.0)},Hook,,0,0,0,,{{\\fad(0,250)\\t(0,300,\\fscx110\\fscy110)}}{title.upper()}
"""
    t, rows = 0.25, []
    for i, (line, w) in enumerate(zip(lines, weights)):
        d = w * scale
        col = "\\c&H0000E5FF&" if i % 4 == 2 else ""   # every few lines yellow, keeps eyes moving
        rows.append(f"Dialogue: 1,{ts(t)},{ts(t + d)},Sub,,0,0,0,,{{\\fad(60,40)\\t(0,120,\\fscx108\\fscy108)\\t(120,220,\\fscx100\\fscy100){col}}}{line.upper()}")
        t += d
    open(path, "w", encoding="utf-8").write(head + "\n".join(rows) + "\n")


def _get(url, timeout=30, headers=None):
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers or UA), timeout=timeout).read()


def pixabay(term):
    key = os.environ.get("PIXABAY_KEY", "").strip()
    if not key:
        return []
    q = urllib.parse.urlencode({"key": key, "q": term, "safesearch": "true", "per_page": 50})
    hits = json.loads(_get(f"https://pixabay.com/api/videos/?{q}")).get("hits", [])
    res = []
    for h in hits:
        v = h.get("videos", {})
        src = (v.get("medium") or {}).get("url") or (v.get("small") or {}).get("url")
        thumb = (v.get("medium") or {}).get("thumbnail") or (v.get("small") or {}).get("thumbnail")
        if src and h.get("duration", 0) >= 3:
            res.append(("pixabay", h["id"], src, thumb))
    return res


def pexels(term):
    key = os.environ.get("PEXELS_KEY", "").strip()
    if not key:
        return []
    q = urllib.parse.urlencode({"query": term, "per_page": 15, "orientation": "portrait"})
    vids = json.loads(_get(f"https://api.pexels.com/videos/search?{q}", headers=dict(UA, Authorization=key))).get("videos", [])
    res = []
    for v in vids:
        fs = sorted([f for f in v.get("video_files", []) if f.get("width") and f["width"] <= 1080],
                    key=lambda f: -f["width"])
        if fs and v.get("duration", 0) >= 3:
            res.append(("pexels", v["id"], fs[0]["link"], v.get("image")))
    return res


def shows_animal(thumb_url, animal):
    """Gemini vision check: does this stock clip really show the animal? (Pixabay search is fuzzy.)"""
    key = os.environ.get("GEMINI_KEY", "").strip()
    if not key or not thumb_url:
        return True
    import base64
    try:
        img = base64.b64encode(_get(thumb_url, timeout=30)).decode()
    except Exception:  # noqa: BLE001
        return True
    q = (f"Does this picture clearly show a real {animal} (the animal itself, not a toy, drawing, person or "
         f"another animal)? Answer only YES or NO.")
    for m in ("gemini-flash-latest", "gemini-flash-lite-latest"):
        try:
            body = {"contents": [{"parts": [{"text": q}, {"inline_data": {"mime_type": "image/jpeg", "data": img}}]}]}
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=60))
            return "YES" in r["candidates"][0]["content"]["parts"][0]["text"].upper()
        except Exception as e:  # noqa: BLE001
            print("vision check", m, str(e)[:100])
    g = os.environ.get("GROQ_KEY", "").strip()
    if g:
        try:
            body = {"model": "meta-llama/llama-4-scout-17b-16e-instruct", "messages": [{"role": "user", "content": [
                {"type": "text", "text": q}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + img}}]}]}
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                "https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + g, "User-Agent": "af/1.0"}), timeout=60))
            return "YES" in r["choices"][0]["message"]["content"].upper()
        except Exception as e:  # noqa: BLE001
            print("vision check groq", str(e)[:100])
    return True


def get_clips(fact, n):
    """Mostly clips of the animal itself (AI-checked). Scenery only if fewer than 4 animal clips exist."""
    files, used = [], set()
    word = fact["animal"].split()[-1].lower()
    animal_terms = [t for t in fact["keywords"] if word in t.lower()] or [fact["animal"]]
    scenery = [t for t in fact["keywords"] if t not in animal_terms]
    for terms, check, limit in ((animal_terms, True, n), (scenery, False, 4)):
        if terms is scenery and len(files) >= 4:
            break
        start = len(files)
        for term in terms:
            try:
                hits = pexels(term) + pixabay(term)
            except Exception as e:  # noqa: BLE001
                print("search failed", term, type(e).__name__)
                continue
            hits = [h for h in hits if h[:2] not in used]
            random.shuffle(hits)
            for src, vid, url, thumb in hits[:12]:
                if len(files) - start >= limit or len(files) >= n:
                    break
                used.add((src, vid))
                if check and not shows_animal(thumb, fact["animal"]):
                    print(f"rejected (not a {fact['animal']}): {src} {vid}")
                    continue
                try:
                    data = _get(url, timeout=90)
                except Exception:  # noqa: BLE001
                    continue
                if len(data) < 50000:
                    continue
                fn = os.path.join(OUT, f"clip{len(files)}.mp4")
                open(fn, "wb").write(data)
                files.append(fn)
                print(f"clip {len(files)}: '{term}' ({src} {vid})")
    return files


def segment(src, per, out, n, offset=0.0):
    z = "min(1+0.0015*on,1.15)" if n % 2 == 0 else "max(1.15-0.0015*on,1)"
    fade = "" if n == 0 else "fade=t=in:st=0:d=0.12,"
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,"
          f"eq=contrast=1.06:saturation=1.2,{fade}fade=t=out:st={per - 0.12:.2f}:d=0.12")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", f"{offset:.2f}", "-i", src,
                    "-t", f"{per:.2f}", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", out], check=True)


def plain(per, n, out):
    c = ["0x1b4332", "0x14213d", "0x3d0e61", "0x5a189a"][n % 4]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={c}:s={W}x{H}:d={per:.2f}:r=30",
                    "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], check=True)


def make_video(fact):
    os.makedirs(OUT, exist_ok=True)
    script = fact["script"].strip() + " " + CH.get("cta", "Follow for more weird animal facts!")
    audio = os.path.join(OUT, "voice.mp3")
    voice(script, audio)
    total = duration(audio) + 0.7
    ass = os.path.join(OUT, "subs.ass")
    write_ass(fact["hook"], script, total, ass)
    rest = max(3, int((total - 4.5) // 2.8))           # fast cuts: 3 x 1.5 s, then ~2.8 s each
    durs = [1.5, 1.5, 1.5] + [(total - 4.5) / rest] * rest
    clips = get_clips(fact, min(len(durs), 12))
    if len(clips) < 2:
        raise SystemExit(f"only {len(clips)} stock clips found: not making a weak video")
    segs = []
    for n, per in enumerate(durs):
        seg = os.path.join(OUT, f"seg{n}.mp4")
        try:
            src = clips[n % len(clips)]
            rep = n // len(clips)
            segment(src, per, seg, n, offset=0 if rep == 0 else min(duration(src) * 0.45 * rep, max(0, duration(src) - per - 0.3)))
        except subprocess.CalledProcessError:
            plain(per, n, seg)
        segs.append(seg)
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for s in segs:
        cmd += ["-i", s]
    cmd += ["-i", audio]
    k = len(segs)
    filt = "".join(f"[{i}:v]" for i in range(k)) + f"concat=n={k}:v=1:a=0[bg];[bg]ass={ass}[v]"
    video = os.path.join(OUT, "video.mp4")
    cmd += ["-filter_complex", filt, "-map", "[v]", "-map", f"{k}:a", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}",
            "-movflags", "+faststart", video]
    subprocess.run(cmd, check=True)
    for f in os.listdir(OUT):
        if f.startswith(("clip", "seg")):
            os.remove(os.path.join(OUT, f))
    return video, script


def meta(fact, script):
    a = fact["animal"]
    title = f"{fact['title']} 🤯 #shorts"
    tags = [a, f"{a} facts", "animal facts", "funny animals", "weird animal facts", "did you know",
            "animals", "nature", "wildlife", "facts", "shorts"]
    hs = "#" + re.sub(r"[^A-Za-z]", "", a.title())
    desc = (f"{script}\n\n{CH.get('name', '')}: funny, weird and 100% true animal facts every day. Subscribe!\n\n"
            f"Clips: Pexels / Pixabay (free license).\n\n{hs} #AnimalFacts #FunnyAnimals #DidYouKnow #Shorts")
    return {"n": fact["n"], "title": title[:100], "description": desc, "tags": tags}


if __name__ == "__main__":
    f = pick(int(sys.argv[1]) if len(sys.argv) > 1 else None)
    print(f"Fact {f['n']}: {f['title']}")
    path, script = make_video(f)
    json.dump(meta(f, script), open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Video ready:", path, f"{duration(path):.1f}s")
