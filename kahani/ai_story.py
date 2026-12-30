"""Fully automatic 'ansuni kahani' video: AI anime pictures (free FLUX) + slow camera motion + Charon voice
(ONE TTS call, so Seerah's Gemini quota is barely touched) + self-made sound effects.
Usage: python kahani/ai_story.py kahani/kawwa.json out.mp4 [--fake]   (--fake: no AI calls, grey pictures)
Prints a small contact sheet of the pictures as base64 between SHEET>>> and <<<SHEET (for checking from the log)."""
import base64
import io
import json
import math
import os
import random
import subprocess
import sys
import urllib.error

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "long")]
import sfx  # noqa: E402

OW, OH, FPS, SR = 1080, 1920, 30, 24000
PW, PH = 768, 1344            # FLUX picture size (9:16, multiple of 16)
XF = 0.6                      # crossfade seconds
rnd = random.Random(5)


def log(*a):
    print(*a, flush=True)


# ---------------- pictures ----------------
def hf_flux(prompt, seed):
    from gradio_client import Client
    o = Client("black-forest-labs/FLUX.1-schnell", token=os.environ.get("HF_TOKEN", "").strip() or None).predict(
        prompt=prompt[:1500], seed=seed, randomize_seed=False, width=PW, height=PH, num_inference_steps=4, api_name="/infer")
    p = o[0] if isinstance(o, (list, tuple)) else o
    return Image.open(p).convert("RGB")


def cf_flux(prompt, seed):
    import gen_pics
    r = gen_pics.cf("@cf/black-forest-labs/flux-2-klein-4b",
                    multipart={"prompt": prompt[:2000], "width": str(PW), "height": str(PH), "seed": str(seed)})
    return Image.open(io.BytesIO(base64.b64decode(r["image"]))).convert("RGB")


def agnes(prompt, seed, refs=()):   # noqa: ARG001 (Agnes takes no seed)
    """Agnes AI (free, secret AGNES_KEY); refs = earlier pictures of the same characters, so their look stays the same."""
    import time
    import urllib.request
    key = os.environ.get("AGNES_KEY", "").strip()
    if not key:
        raise RuntimeError("no AGNES_KEY")
    body = {"model": "agnes-image-2.5-flash", "prompt": prompt, "size": "1K", "ratio": "9:16"}
    if refs:
        body["prompt"] = ("Keep the same characters (same face, hair, clothes, colours) and the same art style as in the reference image"
                          + ("s" if len(refs) > 1 else "") + ", but draw a completely new scene and camera angle: " + prompt)
        body["extra_body"] = {"image": ["data:image/jpeg;base64," + base64.b64encode(open(r, "rb").read()).decode() for r in refs],
                              "response_format": "b64_json"}
    else:
        body["return_base64"] = True
    req = urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"})
    for wait in (65, 65, 0):
        try:
            d = json.loads(urllib.request.urlopen(req, timeout=300).read())["data"][0]
            break
        except urllib.error.HTTPError as e:   # per-minute limit: wait and ask again
            if e.code != 429 or not wait:
                raise
            time.sleep(wait)
    time.sleep(6)
    raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=120).read()
    return Image.open(io.BytesIO(raw)).convert("RGB")


def ok_picture(im):
    a = np.asarray(im.resize((96, 168))).astype(np.float32)
    m, s = a.mean(), a.std()
    g = np.asarray(im.convert("L")).astype(np.float32)
    bars = min(g[:25].mean(), g[-25:].mean()) < 6 or min(g[:, :15].mean(), g[:, -15:].mean()) < 6   # black letterbox bars
    return 25 < m < 235 and s > 18 and not bars


ANATOMY_Q = ("Look very carefully at every animal and person in this picture, one by one. Is any of them deformed or wrong? "
             "Examples: two beaks or two mouths on one head, an extra beak or mouth on the neck or body, extra or missing eyes, "
             "extra or missing legs, extra ears, two heads, two animals merged into one body, an animal with body parts of another animal (for example a bird with antlers or horns, a rabbit with a beak), a strange ring or collar that is "
             "not natural, a body part growing from the wrong place, broken or twisted limbs. Also: are there letters or text? "
             'Reply {"deformed": true or false, "text": true or false, "problem": "very short"}')


def ai_checks(im, desc):
    """Two different vision AIs: both must say no deformed animal and no text; the second must also say it shows the scene."""
    import gen_pics
    b = io.BytesIO()
    im.save(b, "JPEG", quality=88)
    jpg = b.getvalue()
    a = gen_pics.ask_eye(gen_pics.EYE_A, jpg, ANATOMY_Q)
    if not a or a.get("deformed") is not False or a.get("text") is True:
        return False, f"check1 {a}"
    q2 = (ANATOMY_Q[:-len('Reply {"deformed": true or false, "text": true or false, "problem": "very short"}')] +
          f'Also: does the picture clearly show this scene: "{desc}"? '
          'Reply {"deformed": true or false, "text": true or false, "shows": true or false, "problem": "very short"}')
    c = gen_pics.ask_eye(gen_pics.EYE_B, jpg, q2)
    if not c or c.get("deformed") is not False or c.get("text") is True or c.get("shows") is not True:
        return False, f"check2 {c}"
    return True, "ok"


def fill(text, story):
    for k, v in story.get("cast", {}).items():
        text = text.replace("{" + k + "}", v)
    return text


def visuals(story):
    """(line index, picture name, prompt) for every picture; a line may have several prompts = fast cuts."""
    out = []
    for i, sh in enumerate(story["shots"]):
        ps = sh.get("prompts") or [sh["prompt"]]
        for j, pr in enumerate(ps):
            out.append((i, f"p{i:02d}.jpg" if len(ps) == 1 else f"p{i:02d}_{j}.jpg", pr))
    return out


def make_pictures(story, work, fake):
    pics, makers = [], []
    looks = {}     # character -> its first good picture = look reference for its later pictures
    for i, (line, name_, prompt_) in enumerate(visuals(story)):
        sh = {"prompt": prompt_}
        cast_in = [k for k in story.get("cast", {}) if "{" + k + "}" in prompt_]
        refs = list(dict.fromkeys(looks[k] for k in cast_in if k in looks))[:3]
        for k in cast_in:
            looks.setdefault(k, os.path.join(work, name_))
        path = os.path.join(work, name_)
        cache = os.path.join(HERE, "pics", os.path.splitext(os.path.basename(sys.argv[1]))[0], name_)
        if not fake and os.path.exists(cache):
            Image.open(cache).save(path, quality=93)
            pics.append(path)
            makers.append("saved")
            continue
        desc = fill(sh["prompt"], story)
        prompt = desc + ", " + story["look"] + ", correct natural anatomy, every person and animal has exactly one head, two eyes, one mouth, correct number of hands and fingers"
        if fake:
            g = Image.new("RGB", (PW, PH), (90 + 9 * i, 110, 140 - 5 * i))
            ImageDraw.Draw(g).ellipse([200, 500, 560, 860], fill=(230, 200, 120))
            g.save(path)
            pics.append(path)
            makers.append("fake")
            continue
        im, who = None, None
        for attempt in range(5):
            seed = 1000 + i * 17 + attempt
            for name, fn in (("agnes", lambda p, sd: agnes(p, sd, refs if attempt < 3 else ())), ("hf", hf_flux), ("cf", cf_flux)):
                if name == "hf" and attempt >= 2:
                    continue
                try:
                    cand = fn(prompt, seed)
                except Exception as e:  # noqa: BLE001
                    log(f"  shot {i} {name} failed: {str(e)[:140]}")
                    continue
                if not ok_picture(cand):
                    log(f"  shot {i} {name}: picture failed file check, again")
                    continue
                good, why = ai_checks(cand, desc)
                if good:
                    im, who = cand, name
                    break
                log(f"  shot {i} {name}: rejected by AI check: {why}")
            if im is not None:
                break
        if im is None:
            raise SystemExit(f"picture {i} could not be made")
        im.resize((PW, PH)).save(path, quality=93)
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        im.resize((PW, PH)).save(cache, quality=90)
        log(f"shot {i}: picture by {who}")
        pics.append(path)
        makers.append(who)
    return pics, makers


def sheet(pics):
    th = [Image.open(p).resize((96, 168)) for p in pics]
    cols = 8
    rows = math.ceil(len(th) / cols)
    s = Image.new("RGB", (cols * 96, rows * 168))
    for i, t in enumerate(th):
        s.paste(t, ((i % cols) * 96, (i // cols) * 168))
    b = io.BytesIO()
    s.save(b, "JPEG", quality=70)
    print("SHEET>>>" + base64.b64encode(b.getvalue()).decode() + "<<<SHEET")


# ---------------- voice + timing ----------------
def pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def says_cta(mp3):
    """Gemini listens to the voice part: True if it says subscribe / follow / channel (or no answer = unsafe)."""
    key = os.environ.get("GEMINI_KEY", "").strip()
    data = base64.b64encode(open(mp3, "rb").read()).decode()
    q = ("Listen to this Urdu audio. Does the speaker say the word subscribe (سبسکرائب), follow (فالو) or channel (چینل), "
         "or ask the listener to like, share or follow, anywhere? Reply JSON only: {\"cta\": true or false}")
    import urllib.request
    for model in ("gemini-flash-lite-latest", "gemini-flash-latest"):
        body = {"contents": [{"parts": [{"text": q}, {"inline_data": {"mime_type": "audio/mp3", "data": data}}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                                         data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            out = json.loads(urllib.request.urlopen(req, timeout=120).read())
            txt = "".join(x.get("text", "") for x in out["candidates"][0]["content"]["parts"])
            r = json.loads(txt[txt.index("{"): txt.rindex("}") + 1])
            log(f"   cta check ({model}): {r}")
            return bool(r.get("cta"))
        except Exception as e:  # noqa: BLE001
            log(f"   cta check {model} failed: {str(e)[:120]}")
    return True


F_STYLE = (" Pronounce the letter F / ف exactly as the English F in 'fail' and 'father': upper teeth on the lower lip, "
           "soft continuous air. Never the Hindi 'ph' sound.")


def one_pauses(v):
    import one_take
    return one_take.pauses(v)


def make_voice(story, work, fake):
    """Voice in a few chunks (Gemini cuts long text short), each checked for full length."""
    shots = story["shots"]
    groups, cur, n = [], [], 0
    for i, sh in enumerate(shots):
        if cur and (n + len(sh["text"]) > 330 or sh.get("voice_alone")):   # voice_alone = its own recording, the rest stays as it is
            groups.append(cur)
            cur, n = [], 0
        cur.append(i)
        n += len(sh["text"])
    groups.append(cur)
    CTA = ("سبسکرائب", "subscribe", "فالو", "follow", "چینل")
    for i, sh in enumerate(shots[:-1]):                    # script check: call-to-action only in the LAST line
        if any(w in sh["text"].lower() for w in CTA):
            raise SystemExit(f"line {i} has subscribe/follow in the middle of the story")
    if story.get("voice_cut"):                             # short version: pieces of a voice that is already saved, no new request
        c = story["voice_cut"]
        v = pcm(os.path.join(HERE, "voice", c["file"]))
        nz = np.where(np.abs(v) > 0.01)[0]
        v = v[max(0, nz[0] - 1200):]                       # same start as in one_take.py, so its saved times fit
        ps, out, segs, t = one_pauses(v), [], [], 0.0
        for a, b in c["keep"]:                             # each edge moves to the nearest pause
            a, b = [min((p for p in ps if abs(p - x) < 0.5), key=lambda p: abs(p - x), default=x) if x else 0.0 for x in (a, b)]
            x = v[int(a * SR): int(b * SR)].copy()
            nz = np.where(np.abs(x) > 0.01)[0]
            x = x[max(0, nz[0] - 1200): nz[-1] + 4800]     # at most 0.05 s before and 0.2 s after the words
            n = SR // 100
            x[:n] *= np.linspace(0, 1, n)
            x[-n:] *= np.linspace(1, 0, n)
            log(f"voice cut {a:.2f}-{b:.2f} -> {len(x) / SR:.2f}s")
            out.append(x)
            segs.append((t, t + len(x) / SR))
            t += len(x) / SR
        return np.concatenate(out), segs
    if not fake:                                           # the whole story in one request, if possible
        import one_take
        done = one_take.make(story, os.path.join(HERE, "voice", os.path.splitext(os.path.basename(sys.argv[1]))[0]), pcm, log, F_STYLE)
        if done:
            return done
    parts, segs, t = [], [], 0.0
    for g, idx in enumerate(groups):
        texts = [shots[i].get("say") or shots[i]["text"] for i in idx]      # "say" = spelling for the voice only
        fwords = [w for i in idx for w in shots[i].get("f_words", [])]
        last = g == len(groups) - 1 or bool(shots[groups[g + 1][0]].get("voice_alone"))
        style = story["voice_style"] if last else (
            ". ".join(x for x in story["voice_style"].split(". ") if "subscribe" not in x.lower() and "follow" not in x.lower())
            + " This is the MIDDLE of the story: read ONLY the given text, word for word. Do not add any ending, "
              "do not say subscribe, follow or channel.")
        if fwords:
            style += F_STYLE
        if fake:
            m = int(SR * 0.075 * sum(len(x) for x in texts))
            tt = np.arange(m) / SR
            v = (0.25 * np.sin(tt * 800) * (np.sin(tt * 2.1) > -0.3)).astype(np.float32)
        else:
            from gemini_tts import speak
            need = 0.045 * sum(len(x) for x in texts)      # seconds, very low bound for slow Urdu
            v = None
            import hashlib
            vkey = hashlib.sha1((style + "|".join(texts)).encode()).hexdigest()[:16]
            vcache = os.path.join(HERE, "voice", os.path.splitext(os.path.basename(sys.argv[1]))[0], vkey + ".mp3")
            if os.path.exists(vcache):
                v = pcm(vcache)
                nz = np.where(np.abs(v) > 0.01)[0]
                v = v[max(0, nz[0] - 1200): nz[-1] + 2400]
                if len(v) / SR > 0.12 * sum(len(x) for x in texts) or (not last and says_cta(vcache)):
                    v = None
                else:
                    log(f"voice part {g}: saved ({len(v) / SR:.1f}s)")
            for attempt in range(0 if v is not None else 3):
                p = os.path.join(work, f"voice{g}.mp3")
                if not speak("\n\n".join(texts), p, voice="Charon", style=style + "\n\n"):
                    raise SystemExit("TTS failed (free limit)")
                cand = pcm(p)
                nz = np.where(np.abs(cand) > 0.01)[0]
                cand = cand[max(0, nz[0] - 1200): nz[-1] + 2400]
                log(f"voice part {g}: {len(cand) / SR:.1f}s (need >= {need:.1f}s)")
                too_long = 0.12 * sum(len(x) for x in texts)   # Gemini sometimes repeats lines or adds long silences
                if len(cand) / SR > too_long:
                    log(f"voice part {g}: too long (> {too_long:.1f}s), again")
                    continue
                if not last and says_cta(p):
                    log(f"voice part {g}: says subscribe/follow in the middle, again")
                    continue
                if fwords:
                    from f_check import f_sound
                    fs = f_sound(p, fwords)
                    if not fs:
                        log(f"voice part {g}: F SOUND NOT CHECKED (no answer), check it by hand")
                    elif "ph" in fs.values():
                        log(f"voice part {g}: F sound not right {fs}, again")
                        continue
                if len(cand) / SR >= need:
                    v = cand
                    os.makedirs(os.path.dirname(vcache), exist_ok=True)
                    import shutil
                    shutil.copy(p, vcache)
                    break
            if v is None:
                raise SystemExit(f"voice part {g} came back too short")
        for (a, b) in shot_times(v, texts, t):
            segs.append((a, b))
        parts.append(v)
        gap = np.zeros(int(SR * 0.5), np.float32)
        parts.append(gap)
        t += len(v) / SR + 0.5
    return np.concatenate(parts[:-1]), segs


def shot_times(voice, texts, lead):
    """Split the single voice track into shots: by text length, each cut snapped to the nearest pause."""
    hop = SR // 50
    rms = np.array([np.sqrt(np.mean(voice[i:i + hop] ** 2)) for i in range(0, len(voice) - hop, hop)])
    quiet = rms < max(0.008, np.percentile(rms, 25) * 1.2)
    pauses, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if j - i >= 12:                       # >= 0.24 s of silence
                pauses.append((i + j) / 2 / 50)
            i = j
        else:
            i += 1
    dur = len(voice) / SR
    w = np.array([len(t) for t in texts], np.float32)
    cum = np.cumsum(w)[:-1] / w.sum() * dur
    cuts, last = [], 0.0
    for c in cum:
        best = min((p for p in pauses if p > last + 1.0), key=lambda p: abs(p - c), default=c)
        if abs(best - c) > 2.0:
            best = c
        cuts.append(best)
        last = best
    edges = [0.0] + cuts + [dur]
    return [(lead + edges[k], lead + edges[k + 1]) for k in range(len(texts))]


# ---------------- render ----------------
KINDS = ["in", "left", "out", "right", "in", "up", "punch"]


def captions(story, segs):
    """Urdu phrase captions, one phrase at a time, timed inside each line by text length. Drawn with PIL (raqm)."""
    import re
    from PIL import ImageFont
    font = ImageFont.truetype(os.path.join(ROOT, "long", "assets", "fonts", "NotoNastaliqUrdu-Bold.ttf"), 64,
                              layout_engine=ImageFont.Layout.RAQM)
    rows = []
    for (a, b), sh in zip(segs, story["shots"]):
        parts = [x.strip() for x in re.split(r"(?<=[،۔!؟,])\s*", sh["text"]) if x.strip()]
        w = [len(x) for x in parts]
        t = a
        for x, n in zip(parts, w):
            d = (b - a) * n / sum(w)
            box = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), x, font=font, direction="rtl", stroke_width=6)
            tw, th = box[2] - box[0] + 40, box[3] - box[1] + 40
            if tw > OW - 60:                                   # very long phrase: shrink
                f2 = ImageFont.truetype(font.path, int(64 * (OW - 60) / tw), layout_engine=ImageFont.Layout.RAQM)
            else:
                f2 = font
            box = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), x, font=f2, direction="rtl", stroke_width=6)
            spr = Image.new("RGBA", (box[2] - box[0] + 40, box[3] - box[1] + 40), (0, 0, 0, 0))
            ImageDraw.Draw(spr).text((20 - box[0], 20 - box[1]), x, font=f2, fill=(255, 255, 255, 255), direction="rtl",
                                     stroke_width=6, stroke_fill=(15, 15, 15, 255))
            rows.append((t, t + d, spr))
            t += d
    return rows


def grade(im):
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(im).enhance(1.1)
    im = ImageEnhance.Color(im).enhance(1.12)
    a = np.asarray(im).astype(np.int16)
    a[..., 0] += 6
    a[..., 2] -= 6
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def main():
    story = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    fake = "--fake" in sys.argv
    work = os.path.join(os.path.dirname(os.path.abspath(out)), "ai_story_work")
    os.makedirs(work, exist_ok=True)
    vis = visuals(story)
    pics, makers = make_pictures(story, work, fake)
    sheet(pics)
    short = bool(story.get("short"))      # 30-40 s test version: starts at once
    lead, tail = (0.05, 0.8) if short else (0.4, 2.0)
    voice, segs = make_voice(story, work, fake)
    target = float(story.get("max_seconds", 88))
    vd = len(voice) / SR
    if vd > target:                       # Gemini reads slowly: speed up (pitch kept) to fit
        sp = min(1.35, vd / target)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                              "-filter:a", f"atempo={sp:.3f}", "-f", "f32le", "-"],
                             input=voice.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
        voice = np.frombuffer(raw, np.float32).copy()
        segs = [(x / sp, y / sp) for (x, y) in segs]
        log(f"voice {vd:.1f}s -> x{sp:.2f} -> {len(voice) / SR:.1f}s")
    segs = [(a + lead, b + lead) for (a, b) in segs]
    full = np.concatenate([np.zeros(int(SR * lead), np.float32), voice, np.zeros(int(SR * tail), np.float32)])
    total = len(full) / SR

    # picture times: each line's time (until the next line starts) split evenly between its pictures
    starts = [0.0] + [segs[k][0] - 0.15 for k in range(1, len(segs))] + [total]
    vt = []
    for k in range(len(segs)):
        idx = [n for n, v in enumerate(vis) if v[0] == k]
        a, b = starts[k], starts[k + 1]
        for m, n in enumerate(idx):
            vt.append((a + (b - a) * m / len(idx), a + (b - a) * (m + 1) / len(idx), k))

    # Masab, 28 Dec: no "tik tik" and no music. These effects tick (short sharp hits) or play notes, so they are left out.
    muted = {"plop", "heartbeat", "walk", "run", "flap", "birds", "chicks", "crickets", "lock", "win", "drone"}
    keep = lambda fxs: [x for x in fxs or [] if x[0] not in muted]
    fx = sfx.mix(len(full), segs, [{**s, "sfx": keep(s.get("sfx"))} for s in story["shots"]], keep(story.get("ambient")))
    # Masab, 30 Dec: the whoosh at each new picture sounds like a page being turned; stories with "quiet" get voice only (nasheed is mixed in later)
    if story.get("quiet"):
        fx = np.zeros(len(full), np.float32)
    for n in range(1, len(vt) if not story.get("quiet") else 0):   # whoosh on every cut
        w = sfx.whoosh(SR) * (0.16 if vt[n][2] == vt[n - 1][2] else 0.1)
        s0 = max(0, int((vt[n][0] - 0.35) * SR))
        fx[s0:s0 + len(w)] += w[:len(fx) - s0]
    talking = np.convolve((np.abs(full) > 0.02).astype(np.float32), np.ones(SR // 5) / (SR // 5), mode="same")
    fx *= 1 - 0.4 * np.clip(talking * 3, 0, 1)
    mix = np.clip(full + fx * 0.8, -1, 1)
    wav = os.path.join(work, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav],
                   input=mix.astype(np.float32).tobytes(), check=True)
    caps = captions(story, segs)

    BW, BH = int(OW * 1.25), int(OH * 1.25)
    big = [np.asarray(grade(Image.open(p).resize((BW, BH), Image.LANCZOS))) for p in pics]
    yy, xx = np.mgrid[0:OH, 0:OW]
    vig = 1 - 0.42 * np.clip(((xx - OW / 2) / (OW * 0.6)) ** 2 + ((yy - OH / 2) / (OH * 0.6)) ** 2, 0, 1)
    vig = (vig * 256).astype(np.uint16)[..., None]
    g = np.random.default_rng(2)
    grains = [np.repeat(np.repeat(g.normal(0, 7, (OH // 2, OW // 2, 1)).astype(np.int16), 2, 0), 2, 1) for _ in range(5)]
    motes = [(rnd.uniform(0, OW), rnd.uniform(0, OH), rnd.uniform(2, 5), rnd.uniform(8, 25), rnd.uniform(0, 6)) for _ in range(30)]

    def view(n, tt):
        a, b, _ = vt[n]
        p = min(1.0, max(0.0, (tt - a) / max(0.1, b - a)))
        e = p * p * (3 - 2 * p) * 0.5 + p * 0.5
        kind = KINDS[n % len(KINDS)]
        if kind == "punch":                # quick punch-in then slow drift
            z = 1.0 + 0.22 * min(1.0, p * 5) ** 0.5 + 0.04 * p
        else:
            z = 1.0 + 0.24 * (e if kind == "in" else (1 - e) if kind == "out" else 0.45)
        cw, ch = BW / z, BH / z
        mx, my = BW - cw, BH - ch
        x0, y0 = {"left": (mx * (1 - e), my / 2), "right": (mx * e, my / 2), "up": (mx / 2, my * (1 - e))}.get(kind, (mx / 2, my / 2))
        x0 += 3 * math.sin(tt * 1.7 + n)    # small handheld feel
        y0 += 3 * math.cos(tt * 1.3 + n)
        x0, y0 = min(max(x0, 0), mx), min(max(y0, 0), my)
        im = Image.fromarray(big[n]).crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((OW, OH), Image.BILINEAR)
        return np.asarray(im)

    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        tt = f / FPS
        n = 0
        for i, (a, _, _) in enumerate(vt):
            if tt >= a:
                n = i
        frame = view(n, tt)
        # crossfade only when the story line changes; hard cut (with whoosh) inside a line
        if n + 1 < len(vt) and vt[n + 1][2] != vt[n][2] and tt > vt[n][1] - XF / 2:
            w = min(1.0, (tt - (vt[n][1] - XF / 2)) / XF)
            frame = (frame.astype(np.uint16) * int((1 - w) * 256) + view(n + 1, tt).astype(np.uint16) * int(w * 256) >> 8).astype(np.uint8)
        frame = (frame.astype(np.uint16) * vig >> 8).astype(np.int16)
        frame = np.clip(frame + grains[f % 5], 0, 255).astype(np.uint8)
        im = Image.fromarray(frame)
        d = ImageDraw.Draw(im, "RGBA")
        for (x, y, r, sp_, ph) in motes:
            px = (x + 12 * math.sin(tt * 0.5 + ph)) % OW
            py = (y - sp_ * tt) % OH
            d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 236, 190, int(60 + 40 * math.sin(tt * 1.3 + ph))))
        for (c0, c1, spr) in caps:
            if c0 <= tt < c1:
                im.paste(spr, ((OW - spr.width) // 2, int(OH * 0.70) - spr.height // 2), spr)
                break
        arr = np.asarray(im)
        fade = min(1.0, (total - tt) / 0.5) if short else min(1.0, tt / 0.3, (total - tt) / 1.2)
        if fade < 0.999:
            arr = (arr.astype(np.uint16) * int(max(0, fade) * 256) >> 8).astype(np.uint8)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close()
    ff.wait()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                               capture_output=True, text=True).stdout.strip() or 0)
    checks = {"pictures": len(pics) == len(vis), "length": (28 <= dur <= 42) if short else (55 <= dur <= 130),
              "voice length": len(voice) / SR >= 0.045 * sum(len(s["text"]) for s in story["shots"])}
    log("checks:", checks)
    if not all(checks.values()):
        raise SystemExit("final check failed")
    log("done", out, round(total, 1), "s", "pictures:", ",".join(makers))


if __name__ == "__main__":
    main()
