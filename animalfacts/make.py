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
DIR = os.path.abspath(os.environ.get("FACTS_DIR") or HERE)   # same engine for other channels (spacefacts/)
OUT = os.path.join(DIR, "out")
USED = os.path.join(DIR, "used.json")
SKIP = os.path.join(DIR, "skip.json")   # facts with no real clips: never picked again (saved even when the run fails)
FACTS = json.load(open(os.path.join(DIR, "facts.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(DIR, "channel.json"), encoding="utf-8"))
W, H = 1080, 1920
PACK = {}
FONT = "Noto Sans"
UA = {"User-Agent": "AnimalFactsShorts/1.0"}
EDGE_VOICE = "en-US-GuyNeural"
STYLE = ("Read this like a funny, upbeat YouTube Shorts narrator with great comedic timing: energetic, "
         "playful, a little sarcastic, quick pace, tiny dramatic pauses before punchlines, clear American "
         "English. Read the last line with a smile.\n\n")
STYLE2 = ("You are a real American YouTuber recording a Short in one take, talking to a friend, not reading. "
         "Sound 100% human, never like a narrator or an AI voice: relaxed, conversational, natural American accent, "
         "a smile in your voice, small natural breaths. Speed up on the easy parts, slow down and lean on the surprising "
         "words, take a tiny pause right before each punchline, and let the funny lines sound amused, like you can't "
         "believe it yourself. Questions should sound like real questions. Keep it lively but not shouty.\n\n")


def pick(force):
    if force is not None:
        return next(f for f in FACTS if f["n"] == force)
    used = json.load(open(USED)) if os.path.exists(USED) else []
    skip = json.load(open(SKIP)) if os.path.exists(SKIP) else []
    left = [f for f in FACTS if f["n"] not in used and f["n"] not in skip]
    if not left:
        sys.exit("All animal facts used: add new ones to facts.json")
    f = next((x for x in left if x.get("exact")), None) or next((x for x in left if x.get("trend")), left[0])   # exact trending topic first, then other trend facts
    json.dump(used + [f["n"]], open(USED, "w"))
    return f


async def _edge(text, path):
    import edge_tts
    await edge_tts.Communicate(text, EDGE_VOICE, rate="+8%").save(path)


def voice(text, path):
    sys.path.insert(0, os.path.dirname(HERE))
    from gemini_tts import speak
    if os.environ.get("GEMINI_VOICE") and speak(text, path, voice=CH.get("voice"), style=CH.get("voice_style") or (STYLE2 if (CH.get("voice_v2") or os.environ.get("VOICE_V2") == "1") else STYLE)):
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
Dialogue: 2,{ts(max(0, total - 2.2))},{ts(total)},Hook,,0,0,0,,{{\\fad(150,0)}}FOLLOW FOR MORE!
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


def nasa(term):
    """NASA video library (public domain). Only when the channel asks for it."""
    if not CH.get("nasa"):
        return []
    q = urllib.parse.urlencode({"q": term, "media_type": "video"})
    items = json.loads(_get(f"https://images-api.nasa.gov/search?{q}", timeout=40)).get("collection", {}).get("items", [])[:6]
    res = []
    for it in items:
        try:
            files = json.loads(_get(it["href"], timeout=30))
            mp4 = [f for f in files if f.endswith("~mobile.mp4")] or [f for f in files if f.endswith("~small.mp4")]
            thumb = next((l["href"] for l in it.get("links", []) if l.get("render") == "image"), None)
            if mp4 and thumb:
                res.append(("nasa", it["data"][0]["nasa_id"], mp4[0].replace("http://", "https://"), thumb))
        except Exception:  # noqa: BLE001
            continue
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


_LAST = [0.0]


def _gemini_eye(key, model, q, img):
    body = {"contents": [{"parts": [{"text": q}, {"inline_data": {"mime_type": "image/jpeg", "data": img}}]}]}
    r = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=60))
    return r["candidates"][0]["content"]["parts"][0]["text"]


def _cf_eye(q, img):
    acc, tok = os.environ.get("CF_ACCOUNT_ID", "").strip(), os.environ.get("CF_TOKEN", "").strip()
    if not (acc and tok):
        raise RuntimeError("no CF")
    body = {"messages": [{"role": "user", "content": [{"type": "text", "text": q},
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + img}}]}], "max_tokens": 10, "temperature": 0}
    r = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/mistralai/mistral-small-3.1-24b-instruct",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "Authorization": "Bearer " + tok}), timeout=90))
    return str(r.get("result", {}).get("response", ""))


def shows_animal(thumb_url, animal):
    """AI eye: does this stock clip really show the animal? Fail-closed: no answer = clip NOT used."""
    import base64
    if not thumb_url:
        return False
    try:
        img = base64.b64encode(_get(thumb_url, timeout=30)).decode()
    except Exception:  # noqa: BLE001
        return False
    q = (CH.get("eye_q") or ("Is the main subject of this photo a real {x}? Answer NO if it is any other animal "
         "(for example a kangaroo, bird, rodent, dog), a toy, a drawing, only a landscape, or if you are unsure. "
         "Answer only YES or NO.")).replace("{x}", animal)
    keys = [k for k in (os.environ.get("GEMINI_KEY", ""), os.environ.get("GEMINI_KEY_2", "")) if k.strip()]
    for attempt in range(3):
        for key in keys:
            for m in ("gemini-flash-latest", "gemini-flash-lite-latest"):
                wait = 4.5 - (time.time() - _LAST[0])          # free tier: stay under ~15 requests/min
                if wait > 0:
                    time.sleep(wait)
                _LAST[0] = time.time()
                try:
                    return _gemini_eye(key.strip(), m, q, img).strip().upper().startswith("YES")
                except Exception as e:  # noqa: BLE001
                    print("eye", m, str(e)[:60])
        try:
            return _cf_eye(q, img).strip().upper().startswith("YES")
        except Exception as e:  # noqa: BLE001
            print("eye cf", str(e)[:60])
        time.sleep(20 * (attempt + 1))
    return False


def _llm(prompt):
    k = os.environ.get("GEMINI_KEY", "").strip()
    for m in ("gemini-flash-latest", "gemini-flash-lite-latest"):
        if not k:
            break
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
                headers={"Content-Type": "application/json"}), timeout=60))
            return r["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:  # noqa: BLE001
            print("llm", m, str(e)[:100])
    g = os.environ.get("GROQ_KEY", "").strip()
    if g:
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=json.dumps({"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": prompt}]}).encode(),
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + g, "User-Agent": "af/1.0"}), timeout=60))
            return r["choices"][0]["message"]["content"]
        except Exception as e:  # noqa: BLE001
            print("llm groq", str(e)[:100])
    return ""


def sentences(script):
    return [x for x in re.split(r"(?<=[.!?])\s+", script.strip()) if x]


def shot_terms(fact, sents):
    """One stock-video search per sentence, ALWAYS containing the animal, matching what that sentence says
    (e.g. 'wombat digging', 'wombat poop'). Fallback: the fact's own animal keywords."""
    a = fact["animal"]
    base = [t for t in fact["keywords"] if a.split()[-1].lower() in t.lower()] or [a]
    prompt = (f"For each numbered sentence of a video about the {a}, write ONE short stock-video search query "
              f"(2-4 words) that shows a real {a} doing or showing what the sentence is about. Every query MUST "
              f"contain the word '{a}'. Never name any other animal. If the sentence has nothing visual, just "
              f"write '{a} close up'. Reply as a JSON list of strings only.\n\n"
              + "\n".join(f"{i + 1}. {x}" for i, x in enumerate(sents)))
    try:
        t = _llm(prompt)
        terms = json.loads(t[t.index("["):t.rindex("]") + 1])
        terms = [str(x).strip() for x in terms][:len(sents)]
    except Exception:  # noqa: BLE001
        terms = []
    out = []
    for i in range(len(sents)):
        x = terms[i] if i < len(terms) else ""
        if a.split()[-1].lower() not in x.lower():
            x = base[i % len(base)]
        out.append(x)
    print("shots:", out)
    return out


def fetch(term, fact, used, k):
    """Up to k AI-checked clips (must show the animal) for one search term."""
    got = []
    try:
        # moving cinematic footage first when the channel asks (NASA reels often start on graphics/talking heads)
        hits = (pixabay(term) + pexels(term) + nasa(term)) if CH.get("pixabay_first") else (nasa(term) + pexels(term) + pixabay(term))
    except Exception as e:  # noqa: BLE001
        print("search failed", term, type(e).__name__)
        return got
    hits = [h for h in hits if h[:2] not in used]
    for src, vid, url, thumb in hits[:8]:      # best-ranked first (more relevant)
        if len(got) >= k:
            break
        used.add((src, vid))
        if not shows_animal(thumb, fact["animal"]):
            print(f"rejected (not a {fact['animal']}): {src} {vid} for '{term}'")
            continue
        try:
            data = _get(url, timeout=90)
        except Exception:  # noqa: BLE001
            continue
        if len(data) < 50000:
            continue
        fn = os.path.join(OUT, f"clip{len(used)}_{vid}.mp4")
        open(fn, "wb").write(data)
        got.append(fn)
        print(f"clip: '{term}' ({src} {vid})")
    return got


def get_clips(fact, sents):
    """Per sentence: clips of the animal matching that sentence; plus a pool of the animal (never another animal)."""
    used, per_sent, cache = set(), [], {}
    for term in shot_terms(fact, sents):
        if term not in cache:
            cache[term] = fetch(term, fact, used, 2)
        per_sent.append(cache[term])
    pool = list(dict.fromkeys(c for cs in per_sent for c in cs))   # unique clips only
    for term in fact["keywords"]:
        if len(pool) >= 6:
            break
        if fact["animal"].split()[-1].lower() in term.lower() and term not in cache:
            cache[term] = fetch(term, fact, used, 2)
            pool += cache[term]
    return per_sent, pool


def segment(src, per, out, n, offset=0.0):
    z = "min(1+0.0015*on,1.15)" if n % 2 == 0 else "max(1.15-0.0015*on,1)"
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,"
          f"eq=contrast=1.06:saturation=1.2")   # hard cuts: no black flash between clips
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", f"{offset:.2f}", "-i", src,
                    "-t", f"{per:.2f}", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", out], check=True)


def too_dark(path):
    """True if the segment is mostly black (some stock clips start/end black, or a seek lands on black)."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf", "blackdetect=d=0.3:pix_th=0.12", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return "black_start" in r.stderr


def plain(per, n, out):
    c = ["0x1b4332", "0x14213d", "0x3d0e61", "0x5a189a"][n % 4]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={c}:s={W}x{H}:d={per:.2f}:r=30",
                    "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], check=True)


def dedupe(text):
    out = []
    for x in re.split(r"(?<=[.!?])\s+", text.strip()):
        if x and (not out or x.strip().lower() != out[-1].strip().lower()):
            out.append(x)
    return " ".join(out)


class FewClips(Exception):
    pass


def too_common(fact):
    """Masab 20 Dec (Wild): flops were overused topics (axolotl regrow, penguin pebbles, giraffe tongue, sloth).
    channel.json "overused": [[animal word, topic regex], ...] -> fact skipped when both are in title+script.
    (An AI "is this well known?" check was tried 20 Dec: it called almost every fact COMMON, even the hits.)"""
    txt = (fact.get("title", "") + " " + fact.get("animal", "") + " " + fact["script"]).lower()
    for animal, topic in CH.get("overused", []):
        if animal in txt and re.search(topic, txt):
            print(f"overused topic: {animal} / {topic}")
            return True
    return False


def tighten(script, maxw=62):
    """Shorts retention: ~20-26 s. LLM trims filler; keeps first + last sentence, adds nothing new."""
    if len(script.split()) <= maxw:
        return script
    ss = sentences(script)
    nums = lambda t: set(re.findall(r"\d[\d,.]*", t))
    try:
        out = _llm("Shorten this YouTube Shorts voiceover to 50-%d words. Keep the FIRST sentence and the LAST "
                   "sentence exactly as written. Cut filler, keep the funniest/most surprising lines. Do NOT add any "
                   "new fact, name or number. Reply with the voiceover text only.\n\n%s" % (maxw, script)).strip().strip('"')
        ok = (out and len(out.split()) <= maxw + 4 and out.startswith(ss[0][:25]) and ss[-1][:20] in out
              and nums(out) <= nums(script))
        if ok:
            print("tighten: llm", len(script.split()), "->", len(out.split()))
            return out
        print("tighten: llm output rejected")
    except Exception as e:  # noqa: BLE001
        print("tighten llm failed:", e)
    keep = [ss[0]]
    for x in ss[1:-1]:
        if len(" ".join(keep + [x, ss[-1]]).split()) > maxw:
            break
        keep.append(x)
    out = " ".join(keep + [ss[-1]])
    print("tighten: rule", len(script.split()), "->", len(out.split()))
    return out


QUIZ = {}
LET = ["A", "B", "C", "D"]


def _quiz(fact, script):
    """Quiz Short (Masab 14 Dec): question + A/B/C/D on screen, 3-2-1, then the answer + the fact. Answer from the script only."""
    t = _llm("From this checked fact script make ONE multiple-choice quiz for a US YouTube Short. JSON only: "
             '{"q": "<question, max 10 words>", "opts": ["<4 options, max 4 words each>"], "ans": <0-3 index of the correct option>, '
             '"title": "<curiosity quiz title, a question, max 55 chars, no emoji>"}. The correct option must be stated in the script; '
             "the 3 wrong options must be clearly wrong but tempting/funny. Do not add any new fact.\n\nScript: " + script)
    m = re.search(r"\{.*\}", t or "", re.S)
    q = json.loads(m.group(0))
    q["ans"] = int(q["ans"])
    assert len(q["opts"]) == 4 and 0 <= q["ans"] <= 3 and q["q"] and 10 <= len(q["title"]) <= 70
    assert all(len(o.split()) <= 5 for o in q["opts"]) and len(q["q"].split()) <= 14
    nums = lambda x: set(re.findall(r"\d+", x))
    assert nums(q["q"] + q["opts"][q["ans"]]) <= nums(script) | {w for w in nums(script)}
    return q


def _speak_trim(text, name, tempo="1.08"):
    raw, fast = os.path.join(OUT, name + ".mp3"), os.path.join(OUT, name + "_f.mp3")
    voice(text, raw)
    if subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                       f"silenceremove=start_periods=1:start_threshold=-45dB,atempo={tempo}", fast]).returncode == 0 \
            and duration(fast) > 1:
        return fast
    return raw


def quiz_audio_ass(fact, script, q, ass):
    p1 = q["q"] + " " + ". ".join(f"{LET[i]}: {o}" for i, o in enumerate(q["opts"])) + ". Comment your answer!"
    a1 = _speak_trim(p1, "q1")
    sil = os.path.join(OUT, "sil.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "3",
                    "-b:a", "128k", sil], check=True)
    p2 = f"It's {LET[q['ans']]}, {q['opts'][q['ans']]}! " + script
    a2 = _speak_trim(p2, "q2")
    audio = os.path.join(OUT, "voice_quiz.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a1, "-i", sil, "-i", a2, "-filter_complex",
                    "[0:a]aresample=24000,aformat=channel_layouts=mono[x];[1:a]aresample=24000,aformat=channel_layouts=mono[y];"
                    "[2:a]aresample=24000,aformat=channel_layouts=mono[z];[x][y][z]concat=n=3:v=0:a=1[a]",
                    "-map", "[a]", "-b:a", "160k", audio], check=True)
    t1 = duration(a1)
    t2 = t1 + 3
    total = duration(audio) + 0.7
    write_ass("", p2, total - t2, ass)
    head, events = open(ass, encoding="utf-8").read().split("[Events]")
    keep = [ln for ln in events.splitlines() if ln.startswith("Dialogue: 1,")]

    def tt(x):
        h, m, sec = x.split(":")
        return int(h) * 3600 + int(m) * 60 + float(sec)

    def sh(ln):
        parts = ln.split(",", 3)
        return f"{parts[0]},{ts(tt(parts[1]) + t2)},{ts(tt(parts[2]) + t2)},{parts[3]}"
    head = head.replace("Style: Brand,", "Style: Q,{f},84,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC8000000,1,0,0,0,100,100,0,0,3,16,0,8,60,60,260,1\n"
                        "Style: Opt,{f},74,&H00FFFFFF,&H00FFFFFF,&H00602000,&HB4602000,1,0,0,0,100,100,0,0,3,18,0,5,90,90,0,1\n"
                        "Style: Cnt,{f},300,&H0000E5FF,&H0000E5FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,12,4,5,0,0,0,1\n"
                        "Style: Brand,".format(f=FONT))
    brand = CH.get("handle") or CH.get("name", "")
    ev = ["Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
          f"Dialogue: 0,{ts(0)},{ts(total)},Brand,,0,0,0,,{brand}",
          f"Dialogue: 2,{ts(0)},{ts(t2 + 2.2)},Q,,0,0,0,,{{\\fad(0,200)}}{q['q'].upper()}",
          f"Dialogue: 2,{ts(max(0, total - 2.2))},{ts(total)},Hook,,0,0,0,,{{\\fad(150,0)}}FOLLOW FOR MORE!"]
    for i, o in enumerate(q["opts"]):
        y = 760 + i * 180
        ev.append(f"Dialogue: 2,{ts(0.15 * i)},{ts(t2)},Opt,,0,0,0,,{{\\pos(540,{y})\\fad(120,0)}}{LET[i]})  {o.upper()}")
        if i == q["ans"]:
            ev.append(f"Dialogue: 3,{ts(t2)},{ts(t2 + 2.2)},Opt,,0,0,0,,{{\\pos(540,{y})\\3c&H00B000&\\4c&H00B000&}}{LET[i]})  {o.upper()}  ✓")
    for k in range(3):
        ev.append(f"Dialogue: 4,{ts(t1 + k)},{ts(t1 + k + 1)},Cnt,,0,0,0,,{{\\fad(0,150)\\t(0,200,\\fscx120\\fscy120)}}{3 - k}")
    # answer captions start once the green answer box is gone
    ev += [sh(ln) for ln in keep if tt(ln.split(",")[1]) + t2 >= t2 + 2.0]
    open(ass, "w", encoding="utf-8").write(head + "[Events]\n" + "\n".join(ev) + "\n")
    return audio, total, p2


def make_video(fact):
    os.makedirs(OUT, exist_ok=True)
    if too_common(fact):
        raise FewClips(f"fact {fact['n']} is too well known (rare_only): skipped")
    # end on the punchline (no spoken "follow" line) so the Short loops; follow shows as text instead
    script = fact["script"].strip()
    PACK.clear()
    # better first line + title + description/tags (ytskills, MIT youtube-agent-skill); fail-safe
    try:
        sys.path.insert(0, os.path.join(HERE, ".."))
        from ytskills.pack import pack_english
        script, t, d, tg = pack_english(fact, script, CH.get("name", "Wild Fact Zoo"), _llm)
        PACK.update(title=t, description=d, tags=tg)
    except Exception as e:  # noqa: BLE001
        print("ytskills skipped:", e)
    # never say the same sentence twice in a row (a new hook line can repeat the script's own opening)
    script = dedupe(script)
    for a_, b_ in CH.get("swap", {}).items():
        if PACK.get("description"):
            PACK["description"] = PACK["description"].replace(a_, b_)
        if PACK.get("tags"):
            PACK["tags"] = [t.replace(a_, b_) for t in PACK["tags"]]
    if CH.get("drop_tags") and PACK.get("tags"):
        PACK["tags"] = [t for t in PACK["tags"] if t not in CH["drop_tags"]]
    if CH.get("extra_tags") and PACK.get("tags"):
        PACK["tags"] = list(dict.fromkeys(PACK["tags"] + CH["extra_tags"]))
    if fact.get("tags") and PACK.get("tags"):   # search phrases from Studio trends go first
        PACK["tags"] = list(dict.fromkeys(fact["tags"] + PACK["tags"]))[:18]
    # first second decides the swipe: keep our punchy opener unless the new one is short AND direct
    orig_first = sentences(fact["script"])[0]
    new_first = sentences(script)[0]
    weak = ("you are about", "you're about", "in this video", "let me", "today", "here's why", "have you ever",
            "did you know", "get ready", "you won't believe", "you will learn", "learn why")
    if new_first != orig_first and (new_first.lower().startswith(weak) or len(new_first.split()) > 11):
        print("hook: kept original opener:", orig_first, "| rejected:", new_first)
        script = dedupe(orig_first + " " + " ".join(sentences(script)[1:]))
        if PACK.get("description"):
            PACK["description"] = "\n".join(dedupe(l) for l in PACK["description"].replace(new_first, orig_first).split("\n"))
    if PACK.get("description"):
        PACK["description"] = "\n".join(dedupe(line) for line in PACK["description"].split("\n"))
    qmode = os.environ.get("ANIMAL_QUIZ") or str(CH.get("quiz", ""))
    quiz_on = qmode == "1" or (qmode == "alt" and fact["n"] % 2 == 0) or (qmode == "quarter" and fact["n"] % 4 == 0)
    script = tighten(script, 48 if quiz_on else int(CH.get("max_words", 62)))   # quiz adds ~10 s up front
    ass = os.path.join(OUT, "subs.ass")
    QUIZ.clear()
    mode = os.environ.get("ANIMAL_QUIZ") or str(CH.get("quiz", ""))
    if mode == "1" or (mode == "alt" and fact["n"] % 2 == 0) or (mode == "quarter" and fact["n"] % 4 == 0):
        try:
            QUIZ.update(_quiz(fact, script))
            audio, total, _ = quiz_audio_ass(fact, script, QUIZ, ass)
            print("QUIZ:", json.dumps(QUIZ))
        except Exception as e:  # noqa: BLE001
            print("quiz skipped:", e)
            QUIZ.clear()
    if not QUIZ and str(CH.get("quiz", "")) in ("alt", "quarter", "howwhy") and os.environ.get("ANIMAL_QUIZ") != "0":
        # the other half: How/Why question first (Masab 14 Dec: 50% quiz, 50% How/Why, compare after a week)
        try:
            qq = _llm("Write ONE short curiosity question (max 9 words) that starts with How or Why, answered by this "
                      "fact script, for a YouTube Short title and first spoken line. It must be perfect, natural English "
                      "grammar (e.g. 'How does a mantis shrimp punch boil water?', not 'Why can mantis shrimp punches boil "
                      "water?'). Normal sentence case. No numbers, no new facts. "
                      "Reply with the question only.\n\n" + script).strip().strip('"').split("\n")[0]
            if re.match(r"^(How|Why)\b", qq) and qq.endswith("?") and len(qq.split()) <= 10 and not re.search(r"\d", qq) \
                    and fact["animal"].split()[-1].lower().rstrip("s") in qq.lower():
                script = qq + " " + script
                # 2 Jan 2027: spoken question stays, but title + first frame keep animal name first
                # + big number (fact title/hook). The How/Why line hid both ("This bird...", no number).
                print("HOWWHY:", qq)
        except Exception as e:  # noqa: BLE001
            print("how/why skipped:", e)
    if not QUIZ:
        audio = os.path.join(OUT, "voice.mp3")
        voice(script, audio)
        # no dead air before the first word: the first second decides the swipe
        try:
            tmpa = audio + ".trim.mp3"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", audio, "-af",
                            "silenceremove=start_periods=1:start_threshold=-45dB,atempo=1.06", tmpa], check=True)
            if duration(tmpa) > 3:
                os.replace(tmpa, audio)
        except Exception as e:  # noqa: BLE001
            print("trim skipped:", e)
        total = duration(audio) + 0.7
        ass = os.path.join(OUT, "subs.ass")
        hook = fact["hook"]
        if fact["animal"].split()[-1].lower() not in hook.lower():
            hook = f"{fact['animal'].upper()}: {hook}"   # frame 1 always names the animal
        write_ass(hook, script, total, ass)
    if total < float(CH.get("min_sec", 0)) or total > float(CH.get("max_sec", 999)):
        raise FewClips(f"{total:.1f}s is outside {CH.get('min_sec')}-{CH.get('max_sec')} s (Masab 20 Dec)")
    rest = max(3, int((total - 4.5) // 2.2))           # fast cuts: 3 x 1.5 s, then ~2.2 s each
    durs = [1.5, 1.5, 1.5] + [(total - 4.5) / rest] * rest
    sents = sentences(script)
    per_sent, pool = get_clips(fact, sents)
    if len(pool) < int(CH.get("min_clips", 4)):   # Wild: 8 (Masab 20 Dec: fewer real clips = repeated shots)
        raise FewClips(f"only {len(pool)} checked clips of the {fact['animal']}: not making a weak video")
    # when is each sentence spoken (same weighting as the captions)
    w = [len(x) + 12 for x in sents]
    ends, acc = [], 0.25
    for x in w:
        acc += x * (total - 0.6) / sum(w)
        ends.append(acc)
    segs, t, uses = [], 0.0, {}
    for n, per in enumerate(durs):
        mid = t + per / 2
        si = next((i for i, e in enumerate(ends) if mid <= e), len(sents) - 1)
        cands = per_sent[si] or pool
        src = min(cands, key=lambda c: uses.get(c, 0))   # least used clip that fits this sentence
        rep = uses.get(src, 0)
        uses[src] = rep + 1
        seg = os.path.join(OUT, f"seg{n}.mp4")
        ok = False
        for cand in [src] + [c for c in pool if c != src]:
            try:
                d = duration(cand)
                off = 0 if rep == 0 else min(d * 0.4 * rep, max(0, d - per - 0.3))
                for o in (off, 0.0):
                    segment(cand, per, seg, n, offset=o)
                    if not too_dark(seg):
                        ok = True
                        break
            except subprocess.CalledProcessError:
                pass
            if ok:
                break
            print("dark/failed segment, trying another clip:", os.path.basename(cand))
        if not ok:
            raise FewClips("could not make a non-black segment")
        segs.append(seg)
        t += per
    if os.environ.get("WILD_REMO") == "1" or (CH.get("remo") and os.environ.get("WILD_REMO") != "0"):
        try:   # Masab 24 Dec: Wild views falling -> new editing (Remotion), old ffmpeg path stays as fallback
            return remo_render(segs, durs, audio, ass, total), script
        except Exception as e:  # noqa: BLE001
            print("remo render failed, old editing instead:", e)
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


REMO = os.path.join(HERE, "..", "spacefacts", "remo")


def remo_render(segs, durs, audio, ass, total):
    """Wild editing v2 (Remotion, spacefacts/remo/src/Wild.tsx): big word-by-word captions with the spoken word
    in yellow, punch-in + shake + flash on every cut, title card slam, progress bar. Quiz boxes/countdown stay ASS
    (burned on top afterwards)."""
    import shutil
    pub = os.path.join(REMO, "public")
    os.makedirs(pub, exist_ok=True)
    for f in os.listdir(pub):
        if f.startswith("w_"):
            os.remove(os.path.join(pub, f))
    clips, t = [], 0.0
    for i, (sg, d) in enumerate(zip(segs, durs)):
        fn = f"w_seg{i}.mp4"
        shutil.copy(sg, os.path.join(pub, fn))
        clips.append({"src": fn, "s": round(t * 30), "d": max(1, round(d * 30))})
        t += d
    shutil.copy(audio, os.path.join(pub, "w_voice" + os.path.splitext(audio)[1]))

    def tt(x):
        h, m, sec = x.split(":")
        return int(h) * 3600 + int(m) * 60 + float(sec)
    head, events = open(ass, encoding="utf-8").read().split("[Events]")
    caps, hooks, keep = [], [], []
    for ln in events.splitlines():
        if not ln.startswith("Dialogue:"):
            keep.append(ln)
            continue
        parts = ln[len("Dialogue:"):].split(",", 9)
        st, en, style, text = tt(parts[1].strip()), tt(parts[2].strip()), parts[3], parts[9]
        plain_t = re.sub(r"\{[^}]*\}", "", text).strip()
        if style == "Sub":
            caps.append({"s": round(st * 30), "e": round(en * 30), "t": plain_t, "y": "\\c&H0000E5FF&" in text})
        elif style == "Hook":
            hooks.append({"s": round(st * 30), "e": round(en * 30), "t": plain_t})
        elif style == "Brand":
            continue
        else:
            keep.append(ln)
    props = {"dur": round(total * 30), "clips": clips, "caps": caps, "hooks": hooks,
             "audio": "w_voice" + os.path.splitext(audio)[1], "brand": CH.get("name", "Wild Fact Zoo")}
    json.dump(props, open(os.path.join(pub, "w_props.json"), "w"), ensure_ascii=False)
    raw = os.path.join(OUT, "remo.mp4")
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "Wild", os.path.abspath(raw), "--props=public/w_props.json",
                    "--concurrency=4", "--crf=19"], check=True, cwd=REMO)
    video = os.path.join(OUT, "video.mp4")
    rest = [ln for ln in keep if ln.startswith("Format:")] + [ln for ln in events.splitlines()
                                                              if ln.startswith("Dialogue:") and ln.split(",")[3] not in ("Sub", "Hook", "Brand")]
    if len(rest) > 1:   # quiz question/options/countdown on top
        left = os.path.join(OUT, "left.ass")
        open(left, "w", encoding="utf-8").write(head + "[Events]\n" + "\n".join(rest) + "\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-vf", f"ass={left}", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", video], check=True)
    else:
        os.replace(raw, video)
    for f in os.listdir(OUT):
        if f.startswith(("clip", "seg")):
            os.remove(os.path.join(OUT, f))
    return video


def meta(fact, script):
    if QUIZ and PACK.get("title"):
        qtxt = QUIZ["q"] + "\n" + "\n".join(f"{LET[i]}) {o}" for i, o in enumerate(QUIZ["opts"])) + "\nComment your answer before the reveal!\n\n"
        return {"n": fact["n"], "title": f"{QUIZ['title']} #quiz #shorts"[:100],
                "description": (qtxt + PACK["description"])[:4900],
                "tags": list(dict.fromkeys(["quiz", "trivia", "guess the answer"] + PACK["tags"]))[:18]}
    if PACK.get("title"):
        # 2 Jan 2027: an LLM title that does not start with the animal name ("This bird...",
        # "How does...") loses to the fact title, which starts with the name + number.
        first = re.findall(r"[a-z]+", PACK["title"].lower())[:1]
        names = {w.rstrip("s") for w in re.findall(r"[a-z]+", fact["animal"].lower())}
        title = PACK["title"] if first and first[0].rstrip("s") in names else fact["title"]
        suffix = " #shorts" if re.search(r"[^\x00-\x7f]", title) else " 🤯 #shorts"
        return {"n": fact["n"], "title": f"{title}{suffix}"[:100],
                "description": PACK["description"][:4900], "tags": PACK["tags"]}
    a = fact["animal"]
    title = f"{fact['title']} 🤯 #shorts"
    tags = [a, f"{a} facts"] + CH.get("extra_tags", ["animal facts", "funny animals", "weird animal facts", "did you know",
                                                     "animals", "nature", "wildlife", "facts", "shorts"])
    hs = "#" + re.sub(r"[^A-Za-z]", "", a.title())
    desc = (f"{script}\n\n{CH.get('name', '')}: funny, weird and 100% true animal facts every day. Subscribe!\n\n"
            f"Clips: Pexels / Pixabay (free license).\n\n{hs} #AnimalFacts #FunnyAnimals #DidYouKnow #Shorts")
    for a_, b_ in CH.get("swap", {}).items():
        desc = desc.replace(a_, b_)
    return {"n": fact["n"], "title": title[:100], "description": desc, "tags": tags}


if __name__ == "__main__":
    force = int(sys.argv[1]) if len(sys.argv) > 1 else None
    for _ in range(1 if force is not None else 8):
        f = pick(force)
        print(f"Fact {f['n']}: {f['title']}")
        try:
            path, script = make_video(f)
            break
        except FewClips as e:      # this animal has too few real stock clips: skip it (stays marked used)
            print("SKIP:", e)
            sk = json.load(open(SKIP)) if os.path.exists(SKIP) else []
            json.dump(sorted(set(sk) | {f["n"]}), open(SKIP, "w"))   # never atak on the same fact again
            for x in os.listdir(OUT):
                if x.startswith(("clip", "seg")):
                    os.remove(os.path.join(OUT, x))
    else:
        sys.exit("no fact with enough real clips")
    json.dump(meta(f, script), open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Video ready:", path, f"{duration(path):.1f}s")
