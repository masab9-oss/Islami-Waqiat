#!/usr/bin/env python3
"""Hairat Facts STORY Short (vertical, ~50-70 s): one true amazing story, calm Charon storyteller, no jokes.

    python hairatfacts/story_short.py hairatfacts/stories/st01.json

Story file: {"id", "title" (Roman Urdu YouTube title), "hook" (big Urdu text on screen for the first seconds),
"beats": [[urdu text, "photo:commons query|clip:pixabay query|..."]]}. Visuals are real only: public-domain
archival photos (Wikimedia Commons) or Pixabay clips, each checked by 2 vision AIs (long_story.visual).
Output hairatfacts/out_story/<id>.mp4 + <id>.json (title/description/tags).
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import long_story as LS  # noqa: E402
ML = LS.ML
W, H = 1080, 1920
LS.W, LS.H, ML.W, ML.H = W, H, W, H
OUT = os.path.join(HERE, "out_story"); LS.OUT = OUT


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def lines(text, n=26):
    out, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) > n and cur:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + ([cur] if cur else [])


def main(path):
    os.makedirs(OUT, exist_ok=True)
    s = json.load(open(path, encoding="utf-8")); sid = s["id"]
    assets = os.path.join(OUT, sid); os.makedirs(assets, exist_ok=True)
    for k, (_, spec) in enumerate(s["beats"]):
        print(f"beat {k}: {spec}", flush=True)
        if not LS.visual(spec, os.path.join(assets, f"{k:02d}")):
            print("NOT READY: no checked visual for beat", k, flush=True); return False
    texts = [b[0] for b in s["beats"]]
    raw = os.path.join(OUT, f"{sid}_raw.wav")
    if not LS.voice(" ".join(texts), raw):
        print("VOICE FAILED (Gemini Charon), no robot fallback", flush=True); return False
    a = os.path.join(OUT, f"{sid}_a.wav")
    ML.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
            "silenceremove=start_periods=1:start_threshold=-45dB,atempo=1.06,apad=pad_dur=1.2", "-ar", "44100", "-ac", "1", a])
    total = ML.dur(a); times = ML.beat_times(texts, a); times[-1] = (times[-1][0], total)
    shots, ev = [], []
    for k, ((b0, b1), t) in enumerate(zip(times, texts)):
        shot = os.path.join(OUT, f"{sid}_shot{k:02d}.mp4"); base = os.path.join(assets, f"{k:02d}")
        if os.path.exists(base + ".mp4"):
            ML.shot_from_clip(base + ".mp4", b1 - b0, shot)
        else:
            ML.shot_from_image(base + ".jpg", b1 - b0, shot, k)
        shots.append(shot)
        ls = lines(t); tot = sum(len(x) for x in ls) or 1; c = b0
        for x in ls:
            e = c + (min(b1, total - 1.0) - b0) * len(x) / tot
            ev.append(f"Dialogue: 1,{ts(c)},{ts(e)},Sub,,0,0,0,,{x}"); c = e
    ev.append(f"Dialogue: 2,{ts(0)},{ts(min(3.5, times[0][1]))},Hook,,0,0,0,,{{\\fad(0,250)}}{s['hook']}")
    ass = os.path.join(OUT, f"{sid}.ass")
    open(ass, "w", encoding="utf-8").write(
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Sub,Noto Naskh Arabic,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,2,2,60,60,430,1\n"
        "Style: Hook,Noto Naskh Arabic,96,&H0000D7FF,&H0000D7FF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,3,18,0,8,50,50,260,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
    lst = os.path.join(OUT, f"{sid}_shots.txt"); open(lst, "w").write("".join(f"file '{q}'\n" for q in shots))
    pic = os.path.join(OUT, f"{sid}_pic.mp4")
    ML.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", pic])
    video = os.path.join(OUT, f"{sid}.mp4")
    ML.run(["ffmpeg", "-y", "-v", "error", "-i", pic, "-i", a, "-vf", f"ass={ass}", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", video])
    credit = "\n".join(LS.CREDITS[-8:])
    desc = (" ".join(texts) + "\n\nحیرت فیکٹس: روز نئی حیرت انگیز سچی کہانیاں اور حقائق، اردو میں۔ Subscribe کریں!\n\n"
            + (credit + " | " if credit else "") + "Video clips: Pixabay.\n\n#shorts #sachikahani #HairatFacts #UrduStories #AmazingStories")
    title = s["title"] if "#" in s["title"] else s["title"] + " #shorts"
    json.dump({"title": title[:100], "description": desc, "tags": ["sachi kahani", "true story urdu", "hairat angez", "urdu stories",
               "amazing true stories", "Hairat Facts"], "lang": "ur", "seconds": round(total, 1)},
              open(os.path.join(OUT, f"{sid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    LS.CREDITS.clear()
    print(f"DONE {sid} {total:.1f} s", flush=True)
    return True


if __name__ == "__main__":
    ok = [main(p) for p in sys.argv[1:]]
    sys.exit(0 if any(ok) else 3)
