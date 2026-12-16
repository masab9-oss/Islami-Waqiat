#!/usr/bin/env python3
"""Hairat Facts: make one vertical Urdu facts video (YouTube Shorts / Reels) on GitHub, no laptop.

Facts are in facts.json (checked scripts). Voice: free Microsoft Urdu voice (edge-tts).
Video: free Pixabay clips (PIXABAY_KEY secret) for the fact's keywords, with Urdu subtitles.

Output in ./out:  video.mp4  +  meta.json (title, description, tags for upload)
Run:  python make.py         (next unused fact)
      python make.py 14      (fact number 14, for testing)
"""
import asyncio
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
USED = os.path.join(HERE, "used.json")
FACTS = json.load(open(os.path.join(HERE, "facts.json"), encoding="utf-8"))
VOICE = os.environ.get("EDGE_VOICE", "").strip() or "ur-PK-AsadNeural"
W, H = 1080, 1920
URDU_FONT = "Noto Naskh Arabic"
TITLE_FONT = "DejaVu Sans"
PIXABAY = "https://pixabay.com/api/videos/"
UA = {"User-Agent": "HairatFacts/1.0"}


# ---------------------------------------------------------------- pick a fact
def pick(force):
    if force is not None:
        return next(f for f in FACTS if f["n"] == force)
    used = json.load(open(USED)) if os.path.exists(USED) else []
    left = [f for f in FACTS if f["n"] not in used]
    if len(left) < 6:  # har qisam ke naye facts AI se (fact-check ke saath)
        try:
            from new_facts import add
            if add(os.path.join(HERE, "facts.json")):
                FACTS[:] = json.load(open(os.path.join(HERE, "facts.json"), encoding="utf-8"))
                left = [f for f in FACTS if f["n"] not in used]
        except Exception as e:  # noqa: BLE001
            print("new facts failed", e)
    if not left:
        print("All facts used: add new ones to facts.json")
        sys.exit(1)
    # category badalti rahe: pichli 3 videos wali category dobara na aaye (har umar ke liye variety)
    left.sort(key=lambda x: (not x.get("exact"), not x.get("trend")))  # bilkul trending topic pehle, phir trend wale
    byn = {x["n"]: x.get("cat") for x in FACTS}
    last = [byn.get(u) for u in used[-3:]]
    f = next((x for x in left if x.get("cat") and x.get("cat") not in last), left[0])
    json.dump(used + [f["n"]], open(USED, "w"))
    return f


# ---------------------------------------------------------------- voice
async def _tts(text, path):
    import edge_tts
    await edge_tts.Communicate(text, VOICE).save(path)


def voice(text, path, style=None):
    sys.path.insert(0, os.path.dirname(HERE))
    from gemini_tts import speak
    style = style or ("Say this like a real Pakistani guy casually telling a friend something amazing, NOT reading: "
             "conversational, lively, natural rhythm, stress the surprising words, tiny natural pauses, smile in the voice, Pakistani Urdu accent.\n\n")
    if speak(text, path, style=style):
        return
    for attempt in range(4):
        try:
            asyncio.run(_tts(text, path))
            if os.path.getsize(path) > 10000:
                return
        except Exception as e:  # noqa: BLE001
            print("voice failed, retrying:", e)
        time.sleep(15 * (attempt + 1))
    raise SystemExit("could not make the voice")


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", path])
    return float(out.decode().strip())


# ---------------------------------------------------------------- subtitles
def chunks(script):
    parts = [p.strip() for p in re.split(r"(?<=[۔؟!])\s+", script) if p.strip()]
    out = []
    for p in parts:
        words = p.split()
        if len(words) <= 8:
            out.append(p)
            continue
        cur = []
        for w in words:
            cur.append(w)
            if (w.endswith("،") and len(cur) >= 4) or len(cur) >= 7:
                out.append(" ".join(cur))
                cur = []
        if cur:
            if len(cur) <= 2 and out:
                out[-1] += " " + " ".join(cur)
            else:
                out.append(" ".join(cur))
    return out


def ts(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(title, script, total, path):
    lines = chunks(script)
    weights = [len(x.replace(" ", "")) + 6 for x in lines]
    scale = (total - 0.4) / sum(weights)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{URDU_FONT},80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,2,70,70,330,1
Style: Title,{TITLE_FONT},64,&H0000CCFF,&H0000CCFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,8,70,70,230,1
Style: Hook,{TITLE_FONT},100,&H0000E5FF,&H0000E5FF,&H00000000,&HC8000000,1,0,0,0,100,100,0,0,1,8,3,8,60,60,260,1
Style: Brand,{TITLE_FONT},40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,2,0,1,3,1,8,70,70,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{ts(0)},{ts(total)},Brand,,0,0,0,,HAIRAT FACTS
Dialogue: 2,{ts(0)},{ts(3.0)},Hook,,0,0,0,,{{\\fad(0,250)\\t(0,300,\\fscx110\\fscy110)}}{title.upper()}
Dialogue: 0,{ts(3.0)},{ts(total)},Title,,0,0,0,,{{\\fad(250,0)}}{title}
"""
    t, rows = 0.2, []
    for line, w in zip(lines, weights):
        d = w * scale
        rows.append(f"Dialogue: 1,{ts(t)},{ts(t + d)},Sub,,0,0,0,,{{\\fad(120,80)}}{line}")
        t += d
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(rows) + "\n")


# ---------------------------------------------------------------- clips (Pixabay, free)
GENERAL = ["nature landscape", "ocean waves", "clouds timelapse", "forest", "night sky stars", "mountains"]


def pixabay_clips(fact, n):
    key = os.environ.get("PIXABAY_KEY", "").strip()
    if not key:
        print("PIXABAY_KEY not set")
        return []
    terms = fact["keywords"][:] + random.sample(GENERAL, len(GENERAL))
    files, used, i = [], set(), 0
    while len(files) < n and i < len(terms) * 2:
        term = terms[i % len(terms)]
        i += 1
        try:
            q = urllib.parse.urlencode({"key": key, "q": term, "safesearch": "true", "per_page": 20})
            hits = json.loads(urllib.request.urlopen(urllib.request.Request(f"{PIXABAY}?{q}", headers=UA),
                                                     timeout=30).read()).get("hits", [])
            hits = [h for h in hits if h.get("id") not in used and h.get("duration", 0) >= 3]
            random.shuffle(hits)
            for h in hits[:3]:
                v = h.get("videos", {})
                src = (v.get("medium") or {}).get("url") or (v.get("small") or {}).get("url")
                if not src:
                    continue
                data = urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=90).read()
                if len(data) < 50000:
                    continue
                fn = os.path.join(OUT, f"clip{len(files)}.mp4")
                open(fn, "wb").write(data)
                if not family_safe(fn):
                    print("clip rejected (not family-safe / unchecked):", h["id"])
                    os.remove(fn)
                    continue
                used.add(h["id"])
                files.append(fn)
                print(f"clip {len(files)}: '{term}' (Pixabay {h['id']})")
                break
        except Exception as e:  # noqa: BLE001
            print("pixabay failed for", term, type(e).__name__)
    return files


_LAST = [0.0]
SAFE_Q = ("You check stock video frames for a conservative Pakistani family YouTube channel. Answer NO if ANY person shows "
          "bare belly, cleavage, bare shoulders/back, short skirt or shorts, swimwear, underwear, tight revealing clothes, "
          "kissing, dancing, or anything suggestive, or if you are unsure. Answer YES only if it is fully modest and family-safe "
          "(animals, nature, objects, or fully clothed people). Answer only YES or NO.")


def _eye(img):
    import base64
    b = base64.b64encode(img).decode()
    keys = [k.strip() for k in (os.environ.get("GEMINI_KEY", ""), os.environ.get("GEMINI_KEY_2", "")) if k.strip()]
    for key in keys * 2:   # dusra chakkar = 429 ke baad dobara koshish
        for m in ("gemini-flash-latest", "gemini-flash-lite-latest"):
            wait = 4.5 - (time.time() - _LAST[0])
            if wait > 0:
                time.sleep(wait)
            _LAST[0] = time.time()
            try:
                body = {"contents": [{"parts": [{"text": SAFE_Q}, {"inline_data": {"mime_type": "image/jpeg", "data": b}}]}]}
                r = json.load(urllib.request.urlopen(urllib.request.Request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}",
                    data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=60))
                return r["candidates"][0]["content"]["parts"][0]["text"].strip().upper().startswith("YES")
            except Exception as e:  # noqa: BLE001
                print("eye", m, str(e)[:60])
    return False


def family_safe(clip):
    """Masab 14 Dec: Pakistani family audience -> koi be-parda / revealing clip kabhi nahi. 3 frames, FAIL-CLOSED."""
    try:
        d = duration(clip)
    except Exception:  # noqa: BLE001
        return False
    for i, f in enumerate((0.15, 0.5, 0.85)):
        jpg = clip + f".{i}.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{d * f:.2f}", "-i", clip, "-frames:v", "1",
                        "-vf", "scale=512:-2", jpg])
        if not os.path.exists(jpg) or not _eye(open(jpg, "rb").read()):
            return False
    return True


def segment(src, per, out, n=0):
    z = "min(1+0.0012*on,1.12)" if n % 2 == 0 else "max(1.12-0.0012*on,1)"   # slow zoom in / out
    if n == 0:   # frame 0 par hi harkat: tez punch-in zoom (78% log pehle 1-2 s mein swipe kar rahe the)
        z = "max(1.25-0.006*on,1.04)"
    fade_in = "" if n == 0 else "fade=t=in:st=0:d=0.2,"   # first frame must be a strong picture, not black
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,"
          f"eq=brightness={0.02 if n == 0 else -0.06}:contrast=1.1:saturation={1.3 if n == 0 else 1.15},{fade_in}fade=t=out:st={per - 0.2:.2f}:d=0.2")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", src, "-t", f"{per:.2f}",
                    "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", out], check=True)


def plain_segment(per, n, out):
    colors = ["0x0a1630", "0x1a0f2e", "0x06261e", "0x2a1206"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                    f"color=c={colors[n % 4]}:s={W}x{H}:d={per:.2f}:r=30", "-c:v", "libx264",
                    "-preset", "veryfast", "-pix_fmt", "yuv420p", out], check=True)


SUBSCRIBE = "ایسے مزید حقائق کے لیے Subscribe کریں۔"


def shape(script):
    """Short and punchy: open with the surprising claim itself (no slow 'Kya aap jante hain'),
    keep the whole fact with its detail (up to 9 sentences, ~45-60 s), end with a natural Subscribe line."""
    s = script.strip()
    for p in ("کیا آپ جانتے ہیں کہ ", "کیا آپ جانتے ہیں "):
        if s.startswith(p):
            s = s[len(p):]
            break
    parts = [p.strip() for p in re.split(r"(?<=[۔؟!])\s+", s) if p.strip()]
    if parts and parts[0].endswith("؟"):
        parts[0] = parts[0][:-1] + "!"
    body, words = [], 0   # 13 Dec: 38 s Shorts pe sirf 28% dekha gaya -> ab ~20-25 s (taqreeban 55 alfaz)
    for p in [p for p in parts if "سبسکرائب" not in p and "Subscribe" not in p]:
        if body and words + len(p.split()) > 85:
            break
        body.append(p)
        words += len(p.split())
    return " ".join(body + [SUBSCRIBE])


def _chatty(script):
    """Script ko 'parhne' ki jagah 'baat karne' wale andaaz mein (Masab 14 Dec: robot jaisa lagta hai). Naya fact/number nahi."""
    try:
        from hook import _ask
        fun = ("Add ONE short light desi joke or funny relatable comparison from everyday Pakistani life "
               "(e.g. ammi, school, load-shedding, chai, rishta wali aunty), playful but respectful, clearly a joke, never mocking anyone. "
               if os.environ.get("HAIRAT_FUN") else "")
        t = _ask(fun + "Rewrite this Urdu Shorts script so it sounds like a real Pakistani friend excitedly TALKING, not reading: "
                 "everyday spoken Urdu, very short sentences, 1-2 natural reactions (e.g. ذرا سوچیں!، یقین نہیں آتا نا؟، ہے نا کمال؟), "
                 "The VERY FIRST words must be the most shocking claim itself as a short punchy line of max 8 words (no greeting, no یار, no کیا آپ جانتے/کیا آپ کو پتا), then explain why/how with the details and numbers given, "
                 "end the explanation with one wow line. Same facts and numbers ONLY, add nothing new. "
                 "75-90 words, keep the last line exactly as it is. Urdu script only. Reply with the script only.\n\n" + script)
        t = " ".join((t or "").split())
        if 50 <= len(t.split()) <= 115 and not re.search(r"[A-Za-z]{3,}", t.replace("Subscribe", "")) \
                and set(re.findall(r"\d+", t)) <= set(re.findall(r"\d+", script)):
            if "Subscribe" not in t:
                t += " " + SUBSCRIBE
            print("CHATTY:", t)
            return t
    except Exception as e:  # noqa: BLE001
        print("chatty skipped", e)
    return script


QUIZ = {}
LET = ["A", "B", "C", "D"]


def _quiz(fact):
    for k in range(3):   # Gemini 429 par khali jawab aata hai -> dobara
        try:
            return _quiz1(fact)
        except Exception as e:  # noqa: BLE001
            print("quiz retry", k, str(e)[:60])
            time.sleep(20)
    return _quiz1(fact)


def _quiz1(fact):
    """Quiz Short (Masab 14 Dec): sawal + A/B/C/D, 3 second countdown, phir jawab. Sahi jawab script se hi."""
    from hook import _ask
    t = _ask("From this checked Urdu fact script make ONE quiz for a Pakistani family YouTube Short. JSON only: "
             '{"q": "<short Urdu question, max 12 words, Urdu script>", "opts": ["<4 short Urdu options, max 4 words each>"], '
             '"ans": <0-3 index of the correct option>, "title": "<Roman Urdu quiz title, max 50 chars, a question>"}. '
             "The correct option must be stated in the script; the 3 wrong options must be clearly wrong. "
             "No new facts.\n\nScript: " + fact["script"])
    m = re.search(r"\{.*\}", t or "", re.S)
    q = json.loads(m.group(0))
    q["title"] = str(q.get("title") or "Urdu GK Quiz")[:70]
    assert len(q["opts"]) == 4 and 0 <= int(q["ans"]) <= 3 and q["q"]
    assert set(re.findall(r"\d+", json.dumps(q, ensure_ascii=False))) - {str(q["ans"])} <= set(re.findall(r"\d+", fact["script"]))
    q["ans"] = int(q["ans"])
    return q


def _silence(sec, path):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(sec),
                    "-b:a", "128k", path], check=True)


QUIZ_STYLE = ("Read this Urdu general-knowledge quiz like a clear, confident Pakistani TV quiz host: natural human voice, "
              "medium pace, serious and respectful, curious tone on the question, clear on the options, "
              "no jokes, no shouting, Pakistani Urdu accent.\n\n")


def _speak_fast(text, name, style=None, tempo="1.1"):
    raw, fast = os.path.join(OUT, name + ".mp3"), os.path.join(OUT, name + "_f.mp3")
    voice(text, raw, style)
    if subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                       f"silenceremove=start_periods=1:start_threshold=-45dB,atempo={tempo}", fast]).returncode == 0:
        return fast
    return raw


def quiz_audio_ass(fact, q, ass):
    """Audio = sawal+options | 3 s countdown | jawab + detail. Screen par sawal, A-D options, 3-2-1, sahi option hara."""
    p1 = q["q"] + " " + "، ".join(f"{LET[i]}: {o}" for i, o in enumerate(q["opts"])) + "۔ کمنٹ میں اپنا جواب لکھیں!"
    a1 = _speak_fast(p1, "q1")
    sil = os.path.join(OUT, "sil.mp3")
    _silence(3, sil)
    # quiz ~35 s: jawab + sirf 2-3 jumle detail (poora script 52 s ban gaya tha)
    sents, body = [x for x in re.split(r"(?<=[۔؟!])\s+", fact["script"]) if x and "Subscribe" not in x], []
    for x in sents:
        if body and len(" ".join(body + [x]).split()) > 40:
            break
        body.append(x)
    p2 = "جواب ہے " + LET[q["ans"]] + "، " + q["opts"][q["ans"]] + "! " + " ".join(body) + " " + SUBSCRIBE
    a2 = _speak_fast(p2, "q2")
    audio = os.path.join(OUT, "voice_quiz.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a1, "-i", sil, "-i", a2, "-filter_complex",
                    "[0:a]aresample=24000,aformat=channel_layouts=mono[x];[1:a]aresample=24000[y];"
                    "[2:a]aresample=24000,aformat=channel_layouts=mono[z];[x][y][z]concat=n=3:v=0:a=1[a]",
                    "-map", "[a]", "-b:a", "160k", audio], check=True)
    t1 = duration(a1)
    t2 = t1 + 3
    total = duration(audio) + 0.8
    write_ass(fact["subject"], p2, total - t2, ass)          # jawab wale subtitles (baad mein shift)
    body = open(ass, encoding="utf-8").read()
    head, events = body.split("[Events]")
    keep = [ln for ln in events.splitlines() if ln.startswith("Dialogue: 1,")]
    def sh(ln):  # shift answer subtitles by t2
        parts = ln.split(",", 3)
        def tt(x):
            h, m, sec = x.split(":")
            return int(h) * 3600 + int(m) * 60 + float(sec)
        return f"{parts[0]},{ts(tt(parts[1]) + t2)},{ts(tt(parts[2]) + t2)},{parts[3]}"
    head = head.replace("Style: Brand,", "Style: Q,{u},82,&H00FFFFFF,&H00FFFFFF,&H00801060,&HB4000000,1,0,0,0,100,100,0,0,3,14,0,8,60,60,300,1\n"
                        "Style: Opt,{u},76,&H00FFFFFF,&H00FFFFFF,&H00904010,&HB4402000,1,0,0,0,100,100,0,0,3,16,0,5,100,100,0,1\n"
                        "Style: Cnt,{d},300,&H0000E5FF,&H0000E5FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,10,4,5,0,0,0,1\n"
                        "Style: Brand,".format(u=URDU_FONT, d=TITLE_FONT))
    ev = ["Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
          f"Dialogue: 0,{ts(0)},{ts(total)},Brand,,0,0,0,,HAIRAT FACTS",
          f"Dialogue: 2,{ts(0)},{ts(t2 + 2.5)},Q,,0,0,0,,{{\\fad(0,200)}}{q['q']}"]
    for i, o in enumerate(q["opts"]):
        y = 720 + i * 190
        ev.append(f"Dialogue: 2,{ts(0)},{ts(t2)},Opt,,0,0,0,,{{\\pos(540,{y})}}{LET[i]})  {o}")
        if i == q["ans"]:
            ev.append(f"Dialogue: 3,{ts(t2)},{ts(t2 + 2.5)},Opt,,0,0,0,,{{\\pos(540,{y})\\3c&H00B000&\\4c&H00B000&}}{LET[i]})  {o}  ✓")
    for k in range(3):
        ev.append(f"Dialogue: 4,{ts(t1 + k)},{ts(t1 + k + 1)},Cnt,,0,0,0,,{{\\fad(0,150)}}{3 - k}")
    ev += [sh(ln) for ln in keep]
    with open(ass, "w", encoding="utf-8") as f:
        f.write(head + "[Events]\n" + "\n".join(ev) + "\n")
    return audio, total


def pixabay_picture(fact):
    """Sawal ke liye ek saaf tasveer (Pixabay photo/illustration), family-safe check ke saath."""
    key = os.environ.get("PIXABAY_KEY", "").strip()
    for term in fact["keywords"][:4]:
        try:
            q = urllib.parse.urlencode({"key": key, "q": term, "safesearch": "true", "per_page": 10,
                                        "orientation": "horizontal"})
            hits = json.loads(urllib.request.urlopen(urllib.request.Request(
                f"https://pixabay.com/api/?{q}", headers=UA), timeout=30).read()).get("hits", [])
            for h in hits[:4]:
                url = h.get("largeImageURL") or h.get("webformatURL")
                data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
                fn = os.path.join(OUT, "pic.jpg")
                open(fn, "wb").write(data)
                small = os.path.join(OUT, "pic_s.jpg")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", fn, "-vf", "scale=512:-2", small])
                if _eye(open(small, "rb").read()):
                    print("picture:", term, h.get("id"))
                    return fn
        except Exception as e:  # noqa: BLE001
            print("picture failed", term, str(e)[:60])
    return None


QCOL = ["&H002828E0&", "&H00207A1E&", "&H00C0501E&", "&H007A1EC8&"]   # laal, hara, neela, gulabi (ASS = BGR)


def quiz_card(fact, q, idx=0, last=True):
    """Masab ki misaal (saanp wala quiz, lakhon views): safed card, peeli patti mein rang-birangi Urdu sawal,
    beech mein saaf tasveer, neeche A/B/C/D. Seedhi saaf awaz, koi mazaq nahi."""
    END = SUBSCRIBE if last else ""
    p1 = (f"سوال نمبر {['', 'ایک', 'دو', 'تین', 'چار', 'پانچ'][idx]}۔ " if 0 < idx <= 5 else "") \
        + q["q"] + " " + "، ".join(f"{LET[i]}، {o}" for i, o in enumerate(q["opts"])) + "۔"
    a1 = _speak_fast(p1, "q1", QUIZ_STYLE, "1.05")
    sil = os.path.join(OUT, "sil.mp3")
    _silence(3, sil)
    sents, body = [x for x in re.split(r"(?<=[۔؟!])\s+", fact["script"]) if x and "Subscribe" not in x and "سبسکرائب" not in x], []
    for x in sents:
        if body and len(" ".join(body + [x]).split()) > 45:
            break
        body.append(x)
    p2 = "صحیح جواب ہے " + LET[q["ans"]] + "، " + q["opts"][q["ans"]] + "۔ " + " ".join(body) + " " + END
    a2 = _speak_fast(p2, "q2", QUIZ_STYLE, "1.05")
    audio = os.path.join(OUT, "voice_quiz.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a1, "-i", sil, "-i", a2, "-filter_complex",
                    "[0:a]aresample=24000,aformat=channel_layouts=mono[x];[1:a]aresample=24000[y];"
                    "[2:a]aresample=24000,aformat=channel_layouts=mono[z];[x][y][z]concat=n=3:v=0:a=1[a]",
                    "-map", "[a]", "-b:a", "160k", audio], check=True)
    t1 = duration(a1)
    t2 = t1 + 3
    total = duration(audio) + 0.8
    qtext = " ".join("{\\c" + QCOL[i % 4] + "}" + w for i, w in enumerate(q["q"].split()))
    ev = [f"Dialogue: 2,{ts(0)},{ts(total)},Q,,0,0,0,,{qtext}"]
    oy = [1390, 1510, 1630, 1750]
    for i, o in enumerate(q["opts"]):
        ev.append(f"Dialogue: 2,{ts(0)},{ts(t2 + 2.5)},Opt,,0,0,0,,{{\\pos(540,{oy[i]})\\c{QCOL[i]}}}{LET[i]})  {o}")
        if i == q["ans"]:
            ev.append(f"Dialogue: 3,{ts(t2)},{ts(t2 + 2.5)},OptOk,,0,0,0,,{{\\pos(540,{oy[i]})}}{LET[i]})  {o}  ✓")
    for k in range(3):
        ev.append(f"Dialogue: 4,{ts(t1 + k)},{ts(t1 + k + 1)},Cnt,,0,0,0,,{{\\pos(540,940)\\fad(0,150)}}{3 - k}")
    lines = chunks(" ".join(body) + " " + END)
    w = [len(x.replace(" ", "")) + 6 for x in lines]
    t, sc = t2 + 2.5, (total - t2 - 2.7) / sum(w)
    for line, x in zip(lines, w):
        ev.append(f"Dialogue: 1,{ts(t)},{ts(t + x * sc)},Ans,,0,0,0,,{{\\fad(100,60)}}{line}")
        t += x * sc
    ass = os.path.join(OUT, f"card{idx}.ass")
    with open(ass, "w", encoding="utf-8") as f:
        f.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Q,{URDU_FONT},92,&H002828E0,&H002828E0,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1
Style: Opt,{URDU_FONT},84,&H00402010,&H00402010,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1
Style: OptOk,{URDU_FONT},84,&H00FFFFFF,&H00FFFFFF,&H0030A030,&H0030A030,1,0,0,0,100,100,0,0,3,18,0,5,60,60,0,1
Style: Cnt,{TITLE_FONT},300,&H002828E0,&H002828E0,&H00FFFFFF,&H64000000,1,0,0,0,100,100,0,0,1,12,4,5,0,0,0,1
Style: Ans,{URDU_FONT},76,&H00301810,&H00301810,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,0,0,2,80,80,190,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""".replace("Style: Q,", "Style: Q,") + "\n".join(ev).replace("Q,,0,0,0,,", "Q,,0,0,0,,{\\pos(540,385)}", 1) + "\n")
    pic = pixabay_picture(fact)
    fr = int(total * 30) + 30
    if pic:
        src = ["-loop", "1", "-i", pic]
        pv = (f"[1:v]scale=1000:700:force_original_aspect_ratio=increase,crop=1000:700,"
              f"zoompan=z='min(1+0.0006*on,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1000x700:fps=30[p]")
    else:
        src = ["-f", "lavfi", "-i", f"color=c=0xE8EEF8:s=1000x700:d={total:.2f}:r=30"]
        pv = "[1:v]null[p]"
    sys.path.insert(0, os.path.dirname(HERE))
    from logo import make_logo
    logo = make_logo("hairat", os.path.join(OUT, "logo.png"))
    video = os.path.join(OUT, f"card{idx}.mp4" if idx else "video.mp4")
    filt = (f"[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0x8A3A1E:t=16,"
            f"drawbox=x=16:y=200:w=1048:h=370:color=0xB0F7FF:t=fill,"
            f"drawbox=x=36:y=596:w=1008:h=708:color=0x8A3A1E:t=4[b];{pv};[b][p]overlay=40:600[c];"
            f"[c]ass={ass}[s];[3:v]format=rgba,scale=150:-1[lg];[s][lg]overlay=30:30[v]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=white:s={W}x{H}:d={total:.2f}:r=30"]
                   + src + ["-i", audio, "-i", logo, "-filter_complex", filt, "-map", "[v]", "-map", "2:a",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", video],
                   check=True)
    fact["script"] = p1 + " " + p2
    return video


def make_video(fact):
    os.makedirs(OUT, exist_ok=True)
    fact = dict(fact, script=shape(fact["script"]))
    mode = os.environ.get("HAIRAT_QUIZ", "")
    if mode == "1" or (mode == "alt" and fact["n"] % 2 == 0):
        try:   # 15 Dec Masab: saanp wale quiz jaisi video; koi chatty/mazaq nahi
            QUIZ.update(fact.get("quiz") or _quiz(fact))
            print("QUIZ:", json.dumps(QUIZ, ensure_ascii=False))
            return quiz_card(fact, QUIZ)
        except Exception as e:  # noqa: BLE001
            print("quiz card failed", e)
            QUIZ.clear()
    fact = dict(fact, script=_chatty(fact["script"]))
    # AI teaser line pehle nahi lagti: seedha sab se hairat wali baat pehle second mein (teaser intro ko slow bana raha tha)
    ass = os.path.join(OUT, "subs.ass")
    if not QUIZ:
        audio = _speak_fast(fact["script"], "voice")   # thori tez awaz = zyada energy, kam second
        total = duration(audio) + 0.8
        write_ass(fact["subject"], fact["script"], total, ass)

    # fast cuts: 1.5 s clips at the start, then a new clip about every 2.5 s
    rest = max(3, int((total - 4.5) // 2.5))
    durs = [1.5, 1.5, 1.5] + [(total - 4.5) / rest] * rest
    clips = pixabay_clips(fact, min(len(durs), 12))
    segs = []
    for n, per in enumerate(durs):
        seg = os.path.join(OUT, f"seg{n}.mp4")
        try:
            if clips:
                segment(clips[n % len(clips)], per, seg, n)
            else:
                plain_segment(per, n, seg)
        except subprocess.CalledProcessError:
            plain_segment(per, n, seg)
        segs.append(seg)

    cmd = ["ffmpeg", "-y", "-v", "error"]
    for s in segs:
        cmd += ["-i", s]
    sys.path.insert(0, os.path.dirname(HERE))
    from logo import make_logo
    logo = make_logo("hairat", os.path.join(OUT, "logo.png"))
    cmd += ["-i", audio, "-i", logo]
    k = len(segs)
    filt = ("".join(f"[{i}:v]" for i in range(k)) + f"concat=n={k}:v=1:a=0[bgv];[bgv]ass={ass}[sv];"
            f"[{k + 1}:v]format=rgba[lg];[sv][lg]overlay=40:140[v]")
    video = os.path.join(OUT, "video.mp4")
    cmd += ["-filter_complex", filt, "-map", "[v]", "-map", f"{k}:a", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}",
            "-movflags", "+faststart", video]
    subprocess.run(cmd, check=True)
    for f in os.listdir(OUT):
        if f.startswith(("clip", "seg")):
            os.remove(os.path.join(OUT, f))
    return video


def meta(fact):
    title = QUIZ.get("title") or _curious_title(fact) or fact["subject"]
    title += " #urduquiz #quiz #shorts" if QUIZ else " 🤯 #shorts #facts"
    desc = (f"{fact['script']}\n\nHairat Facts — roz naye hairat angez haqaiq, Urdu mein. Subscribe karein!\n\n"
            + (f"{QUIZ['q']}\n" + "\n".join(f"{LET[i]}) {o}" for i, o in enumerate(QUIZ["opts"]))
               + "\nAap ka jawab comment mein likhein!\n#urduquiz #generalknowledge #quiz " if QUIZ else "")
            + ("interesting facts about earth #earthfacts " if fact.get("cat") == "zameen" else "")
            + "#HairatFacts #UrduFacts #facts #shorts")
    tags = _tags(fact)
    if QUIZ:
        tags = ["urdu quiz", "general knowledge", "gk quiz urdu", "quiz"] + tags
    if fact.get("cat") == "zameen":
        tags = ["interesting facts about earth", "earth facts"] + tags
    return {"n": fact["n"], "title": title[:100], "description": desc, "tags": tags[:15]}


def _curious_title(fact):
    """Title jawab na khole, sawal/tajassus paida kare (pehle titles poora fact bata dete the, click ki wajah nahi thi)."""
    try:
        from hook import _ask
        t = _ask("Write ONE YouTube Shorts title for this Urdu fact video, in Roman Urdu (Pakistani style), max 55 characters. "
                 "Make people curious so they MUST watch: ask a question or tease, do NOT give away the full answer. "
                 "No new numbers or claims that are not in the script, no clickbait lies, no emojis, no hashtags. "
                 "Reply with the title only.\nSubject: " + fact["subject"] + "\nScript: " + fact["script"])
        t = re.sub(r"[\"*#]", "", (t or "").strip().splitlines()[0] if t and t.strip() else "").strip()
        nums_ok = all(n in fact["script"] + fact["subject"] for n in re.findall(r"\d+", t))
        if 12 <= len(t) <= 60 and nums_ok:
            print("title:", t)
            return t
    except Exception as e:  # noqa: BLE001
        print("title fallback", e)
    return ""


def _tags(fact):
    base = ["facts", "Urdu facts", "Hairat Facts", "did you know", "shorts", "hairat angez haqaiq"]
    try:  # ytskills (yt-seo rules): subject + the fact's own search words, max 15
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
        from ytskills.pack import tags_urdu
        return tags_urdu(fact.get("subject", ""), fact.get("keywords", []), base)
    except Exception as e:  # noqa: BLE001
        print("tags fallback", e)
        return base


MULTI = []
USED_Q = []


def multi_meta(ns):
    first = MULTI[0]
    title = (first.get("title") or "Urdu GK Quiz").split("#")[0].strip()[:55] + " | 5 Sawal #urduquiz #quiz #shorts"
    desc = ("Kitne sawalon ke sahi jawab de sake? Comment mein apna score likhein!\n\n"
            + "\n".join(f"{i + 1}. {q['q']}" for i, q in enumerate(MULTI))
            + "\n\nHairat Facts — roz naya Urdu quiz. Subscribe karein!\n#urduquiz #generalknowledge #gkquiz #HairatFacts")
    tags = ["urdu quiz", "general knowledge", "gk quiz urdu", "quiz", "urdu gk", "hairat facts", "paheliyan",
            "general knowledge quiz", "interesting facts about earth", "Hairat Facts"]
    return {"n": ns[0], "title": title[:100], "description": desc, "tags": tags}


def multi_quiz(ns, spare=(), want=None):
    """Lambi quiz video (Masab ki misaal jaisi): kai sawal ek ke baad ek, Subscribe sirf aakhir mein.
    16 Dec: ek sawal na ban sake (AI 429) to poori video fail na ho -> spare facts se poora karo (kam az kam 3)."""
    os.makedirs(OUT, exist_ok=True)
    want = want or len(ns)
    got = []
    for n in list(ns) + list(spare):
        if len(got) >= want:
            break
        f = dict(pick(n))
        f["script"] = shape(f["script"])
        try:
            q = f.get("quiz") or _quiz(f)
        except Exception as e:  # noqa: BLE001
            print("quiz failed for", n, str(e)[:80])
            continue
        got.append((f, q))
    if len(got) < 3:
        raise SystemExit("3 sawal bhi nahi ban sake (AI quota?)")
    USED_Q[:] = [f["n"] for f, _ in got]
    parts, facts = [], []
    for k, (f, q) in enumerate(got, 1):
        MULTI.append(q)
        print("QUIZ", k, json.dumps(q, ensure_ascii=False))
        parts.append(quiz_card(f, q, k, last=(k == len(got))))
        facts.append(f)
    lst = os.path.join(OUT, "parts.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in parts))
    video = os.path.join(OUT, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    video], check=True)
    return video


if __name__ == "__main__":
    if len(sys.argv) == 1 and os.environ.get("HAIRAT_QUIZ") == "5":   # Masab 15 Dec: roz ek 5-sawal quiz video
        # naye facts pehle; kam hon to purane facts (jo quiz mein nahi aaye) bhi quiz ban sakte hain
        QU = os.path.join(HERE, "quiz_used.json")
        qused = json.load(open(QU)) if os.path.exists(QU) else []
        used = json.load(open(USED)) if os.path.exists(USED) else []
        ns = []
        for _ in range(5):
            if len([f for f in FACTS if f["n"] not in used]) < 3:
                break
            ns.append(pick(None)["n"])
            used = json.load(open(USED))
        old = [f["n"] for f in FACTS if f["n"] in used and f["n"] not in qused and f["n"] not in ns]
        random.shuffle(old)
        spare = old[5 - len(ns):5 - len(ns) + 8]
        ns += old[:5 - len(ns)]
        v = multi_quiz(ns, spare, 5)
        json.dump(qused + USED_Q, open(QU, "w"))
        with open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(multi_meta(USED_Q), fh, ensure_ascii=False, indent=2)
        print("Video ready:", v, f"{duration(v):.1f}s")
        sys.exit(0)
    if len(sys.argv) > 1 and "," in sys.argv[1]:
        v = multi_quiz([int(x) for x in sys.argv[1].split(",")])
        print("Video ready:", v, f"{duration(v):.1f}s")
        sys.exit(0)
    force = int(sys.argv[1]) if len(sys.argv) > 1 else None
    f = pick(force)
    print(f"Fact {f['n']}: {f['subject']}")
    path = make_video(f)
    with open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta(f), fh, ensure_ascii=False, indent=2)
    print("Video ready:", path, f"{duration(path):.1f}s")
