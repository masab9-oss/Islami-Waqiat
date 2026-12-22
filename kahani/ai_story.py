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


def ok_picture(im):
    a = np.asarray(im.resize((96, 168))).astype(np.float32)
    m, s = a.mean(), a.std()
    return 25 < m < 235 and s > 18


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


def make_pictures(story, work, fake):
    pics, makers = [], []
    for i, sh in enumerate(story["shots"]):
        path = os.path.join(work, f"p{i:02d}.jpg")
        cache = os.path.join(HERE, "pics", os.path.splitext(os.path.basename(sys.argv[1]))[0], f"p{i:02d}.jpg")
        if not fake and os.path.exists(cache):
            Image.open(cache).save(path, quality=93)
            pics.append(path)
            makers.append("saved")
            continue
        desc = fill(sh["prompt"], story)
        prompt = desc + ", " + story["look"] + ", correct natural anatomy, every animal has exactly one head, one beak or mouth, two eyes"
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
            for name, fn in (("hf", hf_flux), ("cf", cf_flux)):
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


def make_voice(story, work, fake):
    """Voice in a few chunks (Gemini cuts long text short), each checked for full length."""
    shots = story["shots"]
    groups, cur, n = [], [], 0
    for i, sh in enumerate(shots):
        if cur and n + len(sh["text"]) > 330:
            groups.append(cur)
            cur, n = [], 0
        cur.append(i)
        n += len(sh["text"])
    groups.append(cur)
    parts, segs, t = [], [], 0.0
    for g, idx in enumerate(groups):
        texts = [shots[i]["text"] for i in idx]
        if fake:
            m = int(SR * 0.075 * sum(len(x) for x in texts))
            tt = np.arange(m) / SR
            v = (0.25 * np.sin(tt * 800) * (np.sin(tt * 2.1) > -0.3)).astype(np.float32)
        else:
            from gemini_tts import speak
            need = 0.045 * sum(len(x) for x in texts)      # seconds, very low bound for slow Urdu
            v = None
            import hashlib
            vkey = hashlib.sha1((story["voice_style"] + "|".join(texts)).encode()).hexdigest()[:16]
            vcache = os.path.join(HERE, "voice", os.path.splitext(os.path.basename(sys.argv[1]))[0], vkey + ".mp3")
            if os.path.exists(vcache):
                v = pcm(vcache)
                nz = np.where(np.abs(v) > 0.01)[0]
                v = v[max(0, nz[0] - 1200): nz[-1] + 2400]
                if len(v) / SR > 0.12 * sum(len(x) for x in texts):
                    v = None
                log(f"voice part {g}: saved ({len(v) / SR:.1f}s)")
            for attempt in range(0 if v is not None else 3):
                p = os.path.join(work, f"voice{g}.mp3")
                if not speak("\n\n".join(texts), p, voice="Charon", style=story["voice_style"] + "\n\n"):
                    raise SystemExit("TTS failed (free limit)")
                cand = pcm(p)
                nz = np.where(np.abs(cand) > 0.01)[0]
                cand = cand[max(0, nz[0] - 1200): nz[-1] + 2400]
                log(f"voice part {g}: {len(cand) / SR:.1f}s (need >= {need:.1f}s)")
                too_long = 0.12 * sum(len(x) for x in texts)   # Gemini sometimes repeats lines or adds long silences
                if len(cand) / SR > too_long:
                    log(f"voice part {g}: too long (> {too_long:.1f}s), again")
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
def ken_burns(k):
    kinds = ["in", "out", "left", "right", "up", "in"]
    return kinds[k % len(kinds)]


def main():
    story = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    fake = "--fake" in sys.argv
    work = os.path.join(os.path.dirname(os.path.abspath(out)), "ai_story_work")
    os.makedirs(work, exist_ok=True)
    pics, makers = make_pictures(story, work, fake)
    sheet(pics)
    lead, tail = 0.6, 2.0
    voice, segs = make_voice(story, work, fake)
    target = float(story.get("max_seconds", 88))
    vd = len(voice) / SR
    if vd > target:                       # Gemini reads slowly: speed up (pitch kept) to fit 1-1.5 min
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
    fx = sfx.mix(len(full), segs, story["shots"], story.get("ambient"))
    talking = np.convolve((np.abs(full) > 0.02).astype(np.float32), np.ones(SR // 5) / (SR // 5), mode="same")
    fx *= 1 - 0.4 * np.clip(talking * 3, 0, 1)
    mix = np.clip(full * 1.0 + fx * 0.8, -1, 1)
    wav = os.path.join(work, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav],
                   input=mix.astype(np.float32).tobytes(), check=True)

    # pictures upscaled once to 1.18x of the frame, then the camera moves inside them
    BW, BH = int(OW * 1.18), int(OH * 1.18)
    big = [np.asarray(Image.open(p).resize((BW, BH), Image.LANCZOS)) for p in pics]
    yy, xx = np.mgrid[0:OH, 0:OW]
    vig = 1 - 0.38 * np.clip(((xx - OW / 2) / (OW * 0.62)) ** 2 + ((yy - OH / 2) / (OH * 0.62)) ** 2, 0, 1)
    vig = (vig * 256).astype(np.uint16)[..., None]
    motes = [(rnd.uniform(0, OW), rnd.uniform(0, OH), rnd.uniform(2, 5), rnd.uniform(8, 25), rnd.uniform(0, 6)) for _ in range(40)]

    def view(k, tt):
        a, b = segs[k]
        a2, b2 = a - (lead if k == 0 else XF), b + (tail if k == len(segs) - 1 else XF)
        p = (tt - a2) / max(0.1, b2 - a2)
        p = p * p * (3 - 2 * p) * 0.6 + p * 0.4
        kind = ken_burns(k)
        z = 1.0 + 0.16 * (p if kind == "in" else (1 - p) if kind == "out" else 0.5)
        cw, ch = BW / z, BH / z
        mx, my = BW - cw, BH - ch
        if kind == "left":
            x0, y0 = mx * (1 - p), my / 2
        elif kind == "right":
            x0, y0 = mx * p, my / 2
        elif kind == "up":
            x0, y0 = mx / 2, my * (1 - p)
        else:
            x0, y0 = mx / 2, my / 2
        im = Image.fromarray(big[k]).crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((OW, OH), Image.BILINEAR)
        return np.asarray(im)

    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        tt = f / FPS
        k = 0
        for i, (a, _) in enumerate(segs):
            if tt >= a:
                k = i
        frame = view(k, tt)
        if k + 1 < len(segs) and tt > segs[k][1] - XF / 2:
            w = min(1.0, (tt - (segs[k][1] - XF / 2)) / XF)
            frame = (frame.astype(np.uint16) * int((1 - w) * 256) + view(k + 1, tt).astype(np.uint16) * int(w * 256) >> 8).astype(np.uint8)
        frame = (frame.astype(np.uint16) * vig >> 8).astype(np.uint8)
        im = Image.fromarray(frame)
        d = ImageDraw.Draw(im, "RGBA")
        for (x, y, r, sp, ph) in motes:
            px = (x + 12 * math.sin(tt * 0.5 + ph)) % OW
            py = (y - sp * tt) % OH
            al = int(70 + 50 * math.sin(tt * 1.3 + ph))
            d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 236, 190, al))
        arr = np.asarray(im)
        fade = min(1.0, tt / 0.5, (total - tt) / 1.2)
        if fade < 0.999:
            arr = (arr.astype(np.uint16) * int(max(0, fade) * 256) >> 8).astype(np.uint8)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close()
    ff.wait()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                               capture_output=True, text=True).stdout.strip() or 0)
    checks = {"pictures": len(pics) == len(story["shots"]), "length 55-130s": 55 <= dur <= 130,
              "voice length": len(voice) / SR >= 0.045 * sum(len(s["text"]) for s in story["shots"])}
    log("checks:", checks)
    if not all(checks.values()):
        raise SystemExit("final check failed")
    log("done", out, round(total, 1), "s", "pictures:", ",".join(makers))


if __name__ == "__main__":
    main()
