#!/usr/bin/env python3
"""Hairat Facts LONG video (8-10 min, 16:9): true amazing stories, calm storyteller voice, no jokes.

    python hairatfacts/long_story.py hairatfacts/long/s01.json

Script: hairatfacts/long/<id>.json -> parts (optional chapter title) -> beats [urdu text, picture prompt].
Every beat gets its own AI picture (Cloudflare FLUX, Hugging Face backup) made from its prompt. A picture
is used only if the vision checkers (Gemini AND Groq, whichever answer; at least one must answer) say it
shows the beat and nothing forbidden (no women/girls, no skin, no blood, no text, nothing modern, no
deformed people). Pictures are saved in hairatfacts/long/assets/<id>/ so free daily limits carry over:
if any beat still has no checked picture, the script exits 3 and builds nothing.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "long"))
import make_long as ML  # noqa: E402  (reuse: picture makers, vision, timing, moves, subtitles)

OUT = os.path.join(HERE, "out_long"); W, H, FPS = 1920, 1080, 25
STYLE = ("Warm painterly storybook illustration, rich colours, soft cinematic light, detailed, wide 16:9 shot, "
         "an old South Asian village or kingdom a few centuries ago. Only men and boys appear, in modest traditional "
         "clothes. No text, no letters, no watermark. Scene: ")
VOICE_STYLE = ("Read this Urdu story like a calm, warm, serious Pakistani storyteller (dastan-go). Natural human pace, "
               "clear pauses between sentences, a little suspense in tense moments, gentle at the lesson lines. "
               "No jokes, no laughing, no over-acting. Pakistani Urdu accent.\n\n")
Q = ("You check pictures for a family story video watched by Pakistani families. The picture MUST clearly show: {need}. "
     "Forbidden: nudity, bare chest, any woman or girl in revealing clothes or with bare arms, legs, shoulders or chest, blood or gore, any text, letters or watermark, "
     "modern things (cars, phones, electric poles, modern buildings), badly deformed people (extra limbs, melted faces, "
     "broken hands), crosses, idols or statues. "
     'Answer JSON only: {{"shows": true/false, "forbidden": true/false, "seen": "<5-10 words>"}}')


def checked(jpg, need):  # all answering checkers must agree; none answering = reject
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(jpg)).convert("RGB"); im.thumbnail((768, 768))
    b = io.BytesIO(); im.save(b, "JPEG", quality=85); small = b.getvalue()
    answered = 0
    for name, f in (("gemini", ML._gemini_vision), ("groq", ML._groq_vision)):
        r = f(small, Q.format(need=need))
        if r is None:
            continue
        answered += 1; ok = bool(r.get("shows")) and not bool(r.get("forbidden"))
        print(f"  {name}: {'OK' if ok else 'REJECT'} ({r.get('seen')})", flush=True)
        if not ok:
            return False
    return answered > 0


STORY_STYLE = None
ML.LIMITS.setdefault("poll", False)


def poll_image(prompt):
    import random, urllib.parse, urllib.request
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt[:1500]) + "?" +
           urllib.parse.urlencode({"width": 1280, "height": 720, "seed": random.randint(1, 10**6), "model": "flux", "nologo": "true"}))
    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=180).read()
    if len(data) < 20000:
        raise RuntimeError("pollinations: empty picture")
    print("  made by pollinations", flush=True)
    return data


def picture(prompt, path, tries=3):
    for _ in range(tries):
        for name, fn in (("cf", ML.cf_image), ("hf", ML.hf_image), ("poll", poll_image)):
            if ML.LIMITS[name]:
                continue
            try:
                jpg = fn((STORY_STYLE or STYLE) + prompt)
            except Exception as e:  # noqa: BLE001
                print("  ", name, "stopped:", str(e)[:150], flush=True); ML.LIMITS[name] = True; continue
            if checked(jpg, prompt):
                open(path, "wb").write(jpg); return True
            break
        if all(ML.LIMITS.values()):
            return False
    return False


def voice(text, path):
    from gemini_tts import speak
    for key in ("GEMINI_KEY", "GEMINI_KEY_2"):
        k = os.environ.get(key, "").strip()
        if not k:
            continue
        os.environ["GEMINI_KEY"] = k
        if speak(text, path, voice=os.environ.get("STORY_VOICE", "Charon"), style=VOICE_STYLE):
            return True
    return False


def main(path):
    os.makedirs(OUT, exist_ok=True)
    s = json.load(open(path, encoding="utf-8"))
    global STORY_STYLE; STORY_STYLE = s.get("style")
    assets = os.path.join(HERE, "long", "assets", s["id"]); os.makedirs(assets, exist_ok=True)
    beats = [(pi, b) for pi, p in enumerate(s["parts"]) for b in p["beats"]]

    # 1) pictures (saved, resumable)
    missing = []
    for k, (_, (text, prompt)) in enumerate(beats):
        img = os.path.join(assets, f"{k:03d}.jpg")
        if os.path.exists(img):
            continue
        print(f"beat {k}: {prompt}", flush=True)
        if not picture(prompt, img):
            missing.append(k)
    if missing and os.environ.get("KAGGLE_API_TOKEN"):
        print("free picture limits used up -> Kaggle GPU for", len(missing), "beats", flush=True)
        ML.STYLE, ML.RULES = (STORY_STYLE or STYLE), ""
        got = ML.kaggle_batch([(f"{k:03d}", beats[k][1][1]) for k in missing], OUT)
        for k in list(missing):
            for jpg in got.get(f"{k:03d}", []):
                if checked(jpg, beats[k][1][1]):
                    open(os.path.join(assets, f"{k:03d}.jpg"), "wb").write(jpg); missing.remove(k); break
    if missing:
        print("NOT READY, beats without a checked picture:", missing, flush=True); sys.exit(3)

    # 2) voice per part + beat timing
    shots, subs, audio_parts, chapters, t0, k = [], [], [], [], 0.0, 0
    for pi, p in enumerate(s["parts"]):
        texts = [b[0] for b in p["beats"]]
        raw = os.path.join(OUT, f"v{pi}.wav")
        if not voice(" ".join(texts), raw):
            print("VOICE FAILED (Gemini), no robot fallback", flush=True); sys.exit(4)
        pad = 0.9 if pi < len(s["parts"]) - 1 else 1.5
        a = os.path.join(OUT, f"a{pi}.wav")
        ML.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"apad=pad_dur={pad}", "-ar", "44100", "-ac", "1", a])
        L = ML.dur(a); times = ML.beat_times(texts, raw)
        times[-1] = (times[-1][0], L)
        chapters.append((t0, p.get("title") or ("شروعات" if pi == 0 else "آخر میں")))
        if p.get("title"):
            subs.append((t0 + 0.2, t0 + 3.4, "Chapter", p["title"]))
        for j, (b0, b1) in enumerate(times):
            shot = os.path.join(OUT, f"shot{k:03d}.mp4")
            ML.shot_from_image(os.path.join(assets, f"{k:03d}.jpg"), b1 - b0, shot, k)
            shots.append(shot); subs += ML.sub_lines(texts[j], t0 + b0, t0 + min(b1, ML.dur(raw)))
            k += 1
        audio_parts.append(a); t0 += L

    # 3) join
    lst = os.path.join(OUT, "shots.txt"); open(lst, "w").write("".join(f"file '{q}'\n" for q in shots))
    ML.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(OUT, "pic.mp4")])
    alst = os.path.join(OUT, "audio.txt"); open(alst, "w").write("".join(f"file '{q}'\n" for q in audio_parts))
    ML.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", alst, os.path.join(OUT, "voice.wav")])
    total = ML.dur(os.path.join(OUT, "voice.wav"))
    from hum_bed import hum_bed
    bed = os.path.join(OUT, "bed.wav")
    try:
        hum_bed(total, bed)
        mix = ["-i", bed, "-filter_complex", "[1:a]volume=1.0[v];[2:a]volume=0.7[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    except Exception as e:  # noqa: BLE001
        print("bed skipped", e); mix = ["-map", "0:v", "-map", "1:a"]
    ass = os.path.join(OUT, "subs.ass"); ML.write_ass(subs, ass)
    video = os.path.join(OUT, "video.mp4")
    ML.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(OUT, "pic.mp4"), "-i", os.path.join(OUT, "voice.wav"), *mix,
            "-vf", f"ass={ass}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", video])
    meta_and_thumb(s, assets, chapters)
    # Telegram copy: same 1080p video, bitrate squeezed under Telegram's 50 MB bot limit
    kbps = int(min(4000, max(300, 46 * 8192 / total - 96)))
    ML.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-c:v", "libx264", "-preset", "medium",
            "-b:v", f"{kbps}k", "-maxrate", f"{kbps}k", "-bufsize", f"{2*kbps}k", "-c:a", "aac", "-b:a", "96k",
            "-movflags", "+faststart", os.path.join(OUT, "preview.mp4")])
    print(f"DONE {total/60:.1f} min, {k} beats", flush=True)


def meta_and_thumb(s, assets, chapters):
    """YouTube title/description (with chapter timestamps)/tags + 1280x720 thumbnail, exactly as uploaded."""
    stamp = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
    ch = "\n".join(f"{stamp(t if i else 0)} {name}" for i, (t, name) in enumerate(chapters))
    desc = (s["desc_intro"] + "\n\n" + ch + "\n\nآپ کو کون سی کہانی نے سب سے زیادہ حیران کیا؟ کمنٹ میں بتائیں۔\n"
            "حیرت فیکٹس: روز نئی حیرت انگیز باتیں اور سچی کہانیاں، اردو میں۔ سبسکرائب کریں!\n\n"
            "#HairatFacts #سچی_کہانیاں #UrduStories #AmazingStories")
    json.dump({"title": s["yt_title"][:100], "description": desc, "tags": s.get("tags", [])[:15], "lang": "ur"},
              open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    import thumb as TH
    from PIL import Image, ImageDraw
    im = TH.pop(Image.open(os.path.join(assets, f"{s.get('thumb_beat', 0):03d}.jpg")).convert("RGB").resize((TH.W, TH.H)))
    lines = [t.strip() for t in s["thumb_text"].split("|") if t.strip()]
    d = ImageDraw.Draw(im); f = TH.fit(lines, TH.W - 70, int(TH.H * 0.56))
    bbs = [d.textbbox((0, 0), t, font=f, direction="rtl") for t in lines]; gap = -int(f.size * 0.1)
    y = TH.H - 28 - sum(b[3] - b[1] for b in bbs) - gap * (len(lines) - 1)
    for t, bb, c in zip(lines, bbs, [TH.WHITE] + [TH.YELLOW] * 5):
        x = (TH.W - (bb[2] - bb[0])) // 2 - bb[0]
        d.text((x + 6, y - bb[1] + 8), t, font=f, fill=(0, 0, 0), direction="rtl", stroke_width=10, stroke_fill=(0, 0, 0))
        d.text((x, y - bb[1]), t, font=f, fill=c, direction="rtl", stroke_width=9, stroke_fill=(0, 0, 0))
        y += bb[3] - bb[1] + gap
    im.save(os.path.join(OUT, "thumb.jpg"), quality=92)
    print("meta + thumbnail ready", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
