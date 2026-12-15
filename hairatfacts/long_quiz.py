#!/usr/bin/env python3
"""Hairat Facts LONG QUIZ (16:9, ~8 min): like Masab's GK-quiz example (1 lakh+ views).

    python hairatfacts/long_quiz.py [N_QUESTIONS]

Card per question (1920x1080): white card, brown border, cream band on top with the Urdu question (each word a
different colour), checked family-safe picture on the left, A/B/C/D boxes on the right, 3-2-1 countdown, correct
option turns green, then "صحیح جواب ہے ..." + short why. Voice: Gemini Charon, serious quiz host (no jokes);
ONE voice call per question (question + answer), split at the pause. No robot fallback: a question whose voice
fails is skipped. Questions come from facts.json, never ones in quiz_used.json (shared with the daily quiz Short).
Output hairatfacts/out_quiz/: video.mp4, preview.mp4 (Telegram), thumb.jpg, meta.json, used.json (fact numbers).
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "long")); sys.path.insert(0, ROOT); sys.path.insert(0, HERE)  # HERE first: hairatfacts/make.py, not root make.py
import make as M  # noqa: E402   (Hairat Shorts helpers: _quiz, shape, pixabay_picture, QUIZ_STYLE, QCOL)
import make_long as ML  # noqa: E402
from gemini_tts import speak  # noqa: E402

OUT = os.path.join(HERE, "out_quiz"); W, H = 1920, 1080
LET = ["A", "B", "C", "D"]
NUM = ["", "ایک", "دو", "تین", "چار", "پانچ", "چھ", "سات", "آٹھ", "نو", "دس", "گیارہ", "بارہ", "تیرہ", "چودہ", "پندرہ",
       "سولہ", "سترہ", "اٹھارہ", "انیس", "بیس"]
QUSED = os.path.join(HERE, "quiz_used.json")
FONT, BIG = "Noto Naskh Arabic", "DejaVu Sans"


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def pick(n):
    used = set(json.load(open(QUSED))) if os.path.exists(QUSED) else set()
    pool = [f for f in M.FACTS if f["n"] not in used and f.get("keywords")]
    pool.sort(key=lambda f: (0 if f.get("quiz") else 1, f["n"]))
    out, cats = [], {}
    for f in pool:                      # mix categories: max 3 per category
        if cats.get(f.get("cat"), 0) < 3:
            out.append(f); cats[f.get("cat")] = cats.get(f.get("cat"), 0) + 1
    out += [f for f in pool if f not in out]
    return out[: n + 6]                 # spares for skipped questions


def say(text, path):
    for key in ("GEMINI_KEY", "GEMINI_KEY_2"):
        k = os.environ.get(key + "_SRC", "") or os.environ.get(key, "")
        if not k.strip():
            continue
        os.environ["GEMINI_KEY"] = k.strip()
        if speak(text, path, voice="Charon", style=M.QUIZ_STYLE):
            return True
    return False


def card(i, fact, q, intro, last):
    """One question card -> (video path, seconds)."""
    p1 = intro + f"سوال نمبر {NUM[i]}۔ " + q["q"] + " " + "، ".join(f"{LET[k]}، {o}" for k, o in enumerate(q["opts"])) + "۔"
    sents = [x for x in re.split(r"(?<=[۔؟!])\s+", fact["script"]) if x and "Subscribe" not in x and "سبسکرائب" not in x]
    body = []
    for x in sents:
        if body and len(" ".join(body + [x]).split()) > 45:
            break
        body.append(x)
    end = " آپ کے کتنے جواب صحیح تھے؟ اپنا اسکور کمنٹ میں لکھیں، اور ایسے مزید سوالوں کے لیے حیرت فیکٹس کو سبسکرائب کریں۔" if last else ""
    p2 = "صحیح جواب ہے " + LET[q["ans"]] + "، " + q["opts"][q["ans"]] + "۔ " + " ".join(body) + end
    raw = os.path.join(OUT, f"v{i}.wav")
    if not say(p1 + "\n\n" + p2, raw):
        return None
    (c0, cut), (c1, L) = ML.beat_times([p1, p2], raw)
    a = os.path.join(OUT, f"a{i}.wav")
    ML.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-filter_complex",
            f"[0:a]atrim=0:{cut:.2f},asetpts=N/SR/TB,atempo=1.05[x];anullsrc=r=24000:cl=mono,atrim=0:3[s];"
            f"[0:a]atrim={cut:.2f},asetpts=N/SR/TB,silenceremove=start_periods=1:start_threshold=-45dB,atempo=1.05,apad=pad_dur=0.8[y];"
            "[x]aformat=sample_rates=24000:channel_layouts=mono[x2];[y]aformat=sample_rates=24000:channel_layouts=mono[y2];"
            "[x2][s][y2]concat=n=3:v=0:a=1[o]", "-map", "[o]", "-ar", "44100", a])
    t1 = cut / 1.05; t2 = t1 + 3; total = ML.dur(a)
    qtext = " ".join("{\\c" + M.QCOL[k % 4] + "}" + w for k, w in enumerate(q["q"].split()))
    oy = [365, 505, 645, 785]
    ev = [f"Dialogue: 2,{ts(0)},{ts(total)},Q,,0,0,0,,{{\\pos(960,150)}}{qtext}",
          f"Dialogue: 2,{ts(0)},{ts(total)},Num,,0,0,0,,{{\\pos(1840,60)}}{i}/{NUMQ}"]
    for k, o in enumerate(q["opts"]):
        ev.append(f"Dialogue: 2,{ts(0)},{ts(total)},Opt,,0,0,0,,{{\\pos(1440,{oy[k]})\\c{M.QCOL[k]}}}{LET[k]})  {o}")
        if k == q["ans"]:
            ev.append(f"Dialogue: 3,{ts(t2)},{ts(total)},OptOk,,0,0,0,,{{\\pos(1440,{oy[k]})}}{LET[k]})  {o}  ✓")
    for k in range(3):
        ev.append(f"Dialogue: 4,{ts(t1 + k)},{ts(t1 + k + 1)},Cnt,,0,0,0,,{{\\pos(510,590)\\fad(0,150)}}{3 - k}")
    lines = M.chunks(" ".join(body) + end)
    wts = [len(x.replace(" ", "")) + 6 for x in lines]
    t, sc = t2 + 1.2, (total - t2 - 1.6) / max(1, sum(wts))
    for line, x in zip(lines, wts):
        ev.append(f"Dialogue: 1,{ts(t)},{ts(t + x * sc)},Ans,,0,0,0,,{{\\fad(100,60)}}{line}"); t += x * sc
    ass = os.path.join(OUT, f"c{i}.ass")
    open(ass, "w", encoding="utf-8").write(
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Q,{FONT},78,&H002828E0,&H002828E0,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,80,80,0,1\n"
        f"Style: Num,{BIG},40,&H001E3A8A,&H001E3A8A,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1\n"
        f"Style: Opt,{FONT},62,&H00402010,&H00402010,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1\n"
        f"Style: OptOk,{FONT},62,&H00FFFFFF,&H00FFFFFF,&H0030A030,&H0030A030,1,0,0,0,100,100,0,0,3,26,0,5,0,0,0,1\n"
        f"Style: Cnt,{BIG},260,&H002828E0,&H002828E0,&H00FFFFFF,&H64000000,1,0,0,0,100,100,0,0,1,12,4,5,0,0,0,1\n"
        f"Style: Ans,{FONT},56,&H00301810,&H00301810,&H00FFFFFF,&H00000000,1,0,0,0,100,100,0,0,1,0,0,2,80,80,40,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
    os.makedirs(M.OUT, exist_ok=True)
    pic = M.pixabay_picture(fact)
    fr = int(total * 30) + 30
    if pic:
        keep = os.path.join(OUT, f"p{i}.jpg"); shutil.copy(pic, keep)
        src = ["-loop", "1", "-i", keep]
        pv = (f"[1:v]scale=940:600:force_original_aspect_ratio=increase,crop=940:600,"
              f"zoompan=z='min(1+0.0005*on,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=940x600:fps=30[p]")
    else:
        src = ["-f", "lavfi", "-i", f"color=c=0xE8EEF8:s=940x600:d={total:.2f}:r=30"]; pv = "[1:v]null[p]"
    boxes = "".join(f"drawbox=x=1000:y={y - 58}:w=880:h=116:color=0x8A3A1E@0.9:t=4," for y in oy)
    filt = (f"[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0x8A3A1E:t=18,drawbox=x=18:y=18:w=1884:h=262:color=0xB0F7FF:t=fill,"
            f"drawbox=x=36:y=286:w=948:h=608:color=0x8A3A1E:t=4,{boxes}null[b];{pv};[b][p]overlay=40:290[c];[c]ass={ass}[v]")
    out = os.path.join(OUT, f"c{i}.mp4")
    ML.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=white:s={W}x{H}:d={total:.2f}:r=30"] + src +
           ["-i", a, "-filter_complex", filt, "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", f"{total:.2f}", out])
    return out, total


NUMQ = 16


def main():
    global NUMQ
    NUMQ = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    os.makedirs(OUT, exist_ok=True)
    cards, done, chapters, t = [], [], [], 0.0
    for f in pick(NUMQ):
        if len(done) == NUMQ:
            break
        fact = dict(f, script=M.shape(f["script"]))
        try:
            q = f.get("quiz") or M._quiz(fact)
        except Exception as e:  # noqa: BLE001
            print("skip (no quiz):", f["n"], e); continue
        i = len(done) + 1
        intro = (f"آج کے {NUM[NUMQ]} حیرت انگیز سوال۔ ہر سوال کے بعد تین سیکنڈ ہیں، دیکھتے ہیں آپ کتنے جواب دے سکتے ہیں۔ "
                 if i == 1 else "")
        r = card(i, fact, q, intro, i == NUMQ)
        if not r:
            print("VOICE FAILED for question", i, "-> stop (no robot voice)"); break
        cards.append(r[0]); chapters.append((t, q["q"])); t += r[1]; done.append(f["n"])
        print(f"card {i}: fact {f['n']} {r[1]:.1f}s", flush=True)
    if len(done) < 10:
        print("NOT READY: only", len(done), "questions"); sys.exit(3)
    lst = os.path.join(OUT, "cards.txt"); open(lst, "w").write("".join(f"file '{c}'\n" for c in cards))
    video = os.path.join(OUT, "video.mp4")
    ML.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", video])
    ML.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.0", "-i", cards[0], "-frames:v", "1", "-vf", "scale=1280:720",
            os.path.join(OUT, "thumb.jpg")])
    stamp = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
    desc = (f"اردو جنرل نالج کوئز: {len(done)} حیرت انگیز سوال۔ ہر سوال کے بعد 3 سیکنڈ، پھر صحیح جواب اور وجہ۔ "
            "اپنا اسکور کمنٹ میں لکھیں!\n\n" + "\n".join(f"{stamp(x)} سوال {k + 1}: {qq}" for k, (x, qq) in enumerate(chapters)) +
            "\n\nحیرت فیکٹس: روز نئے حیرت انگیز سوال اور حقائق، اردو میں۔ Subscribe کریں!\nPictures: Pixabay.\n\n"
            "#urduquiz #generalknowledge #gkquiz #HairatFacts #quiz")
    title = f"Urdu GK Quiz: {len(done)} Hairat Angez Sawal | Aap kitne jawab de sakte hain?"
    json.dump({"title": title, "description": desc, "tags": ["urdu quiz", "general knowledge", "gk quiz urdu", "urdu gk",
               "quiz in urdu", "hairat angez sawal", "dilchasp maloomat", "Hairat Facts"], "lang": "ur",
               "minutes": round(t / 60, 1)}, open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(done, open(os.path.join(OUT, "used.json"), "w"))
    kbps = int(min(4000, max(300, 46 * 8192 / t - 96)))
    ML.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-c:v", "libx264", "-preset", "medium", "-b:v", f"{kbps}k",
            "-maxrate", f"{kbps}k", "-bufsize", f"{2 * kbps}k", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart",
            os.path.join(OUT, "preview.mp4")])
    print(f"DONE {len(done)} questions, {t / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
