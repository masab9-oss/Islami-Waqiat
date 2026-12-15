#!/usr/bin/env python3
"""Add the spoken + on-screen Subscribe ending to approved story Shorts (Masab 15 Dec), in place.
    python hairatfacts/story_publish.py DIR st01 st03 ...   (DIR holds stNN.mp4 + stNN.json from hairat_story.yml)"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import long_story as LS  # noqa: E402
ML = LS.ML
LINE = "ایسی ہی حیرت انگیز سچی کہانیوں کے لیے، حیرت فیکٹس کو ابھی سبسکرائب کریں۔"
d, ids = sys.argv[1], sys.argv[2:]
raw = os.path.join(d, "sub_raw.wav")
if not LS.voice(LINE, raw):
    sys.exit("subscribe voice failed (no robot voice)")
tail_a = os.path.join(d, "sub.wav")
ML.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,atempo=1.06,apad=pad_dur=0.8",
        "-ar", "44100", "-ac", "1", tail_a])
L = ML.dur(tail_a)
ass = os.path.join(d, "sub.ass")
open(ass, "w", encoding="utf-8").write(
    "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: S,Noto Naskh Arabic,92,&H00FFFFFF,&H00FFFFFF,&H000000CC,&H000000CC,1,0,0,0,100,100,0,0,3,26,0,5,60,60,0,1\n"
    "Style: T,Noto Naskh Arabic,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,2,2,60,60,430,1\n\n"
    "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    f"Dialogue: 1,0:00:00.00,0:00:{L:05.2f},S,,0,0,0,,{{\\pos(540,820)\\fad(150,0)}}Subscribe کریں 🔔\n"
    f"Dialogue: 1,0:00:00.00,0:00:{L:05.2f},T,,0,0,0,,{LINE}\n")
for sid in ids:
    v = os.path.join(d, f"{sid}.mp4"); last = os.path.join(d, f"{sid}_last.jpg"); tail = os.path.join(d, f"{sid}_tail.mp4")
    ML.run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.3", "-i", v, "-frames:v", "1", last])
    ML.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", last, "-i", tail_a, "-t", f"{L:.2f}", "-vf",
            f"scale=1080:1920,eq=brightness=-0.12,ass={ass},fps=25", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "1", tail])
    out = os.path.join(d, f"{sid}_final.mp4")
    ML.run(["ffmpeg", "-y", "-v", "error", "-i", v, "-i", tail, "-filter_complex",
            "[0:v]fps=25,setsar=1[a];[1:v]setsar=1[b];[0:a]aresample=44100,aformat=channel_layouts=mono[x];[1:a]aresample=44100,aformat=channel_layouts=mono[y];"
            "[a][x][b][y]concat=n=2:v=1:a=1[v][o]", "-map", "[v]", "-map", "[o]", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    os.replace(out, v)
    m = json.load(open(os.path.join(d, f"{sid}.json"), encoding="utf-8")); m["seconds"] = round(ML.dur(v), 1)
    json.dump(m, open(os.path.join(d, f"{sid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(sid, "final", m["seconds"], "s", flush=True)
