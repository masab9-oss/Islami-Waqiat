"""Cosmic loop Short (27 Dec, Masab + Muse review): props for the Remotion composition "Loop" (src/Loop.tsx).
Scripts in spacefacts/loops.json: easy big number on frame 1, chat, POV on the music drop, info with the
name, question at the end, seamless loop, 12 s, 1 per day.

  python spacefacts/remo/prep_loop.py <n|next> [music_url_or_file]
writes spacefacts/remo/public/{props.json, music.wav, tex_*.jpg} and spacefacts/out/meta.json.
`next` takes the first unused script and records it in spacefacts/loops_used.json; exits 3 when none is left.
"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
PUB = os.path.join(HERE, "public")
OUT = os.path.join(DIR, "out")
sys.path.insert(0, os.path.join(DIR, "edit"))
import edit2 as E2  # noqa: E402  (music analysis: drop + beat)

FPS, DUR = 30, 360
T = [66, 98, 130, 162, 200, 290]   # hook end, chat 2, chat 3, POV (= music drop), info, question
USED = os.path.join(DIR, "loops_used.json")


def main():
    loops = json.load(open(os.path.join(DIR, "loops.json")))
    used = json.load(open(USED)) if os.path.exists(USED) else []
    if sys.argv[1] == "next":
        left = [x for x in loops if x["n"] not in used]
        if not left:
            print("no unused loop script left: add more to spacefacts/loops.json")
            sys.exit(3)
        L = left[0]
        json.dump(used + [L["n"]], open(USED, "w"))
    else:
        L = next(x for x in loops if x["n"] == int(sys.argv[1]))
    os.makedirs(PUB, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(PUB):
        if f.startswith(("img_", "tex_")) or f in ("props.json", "music.wav"):
            os.remove(os.path.join(PUB, f))
    for b in {L["scene"]["body"], L["scene"].get("comp") or "earth", "moon", "earth"}:
        src = os.path.join(DIR, "edit", "tex", b + ".jpg")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(PUB, f"tex_{b}.jpg"))
    music = sys.argv[2] if len(sys.argv) > 2 else ""
    credit = os.environ.get("MUSIC_CREDIT", "")
    if not music:
        ms = json.load(open(os.path.join(DIR, "edit", "music.json")))
        pick = ms[L["n"] % len(ms)]
        music, credit = pick["url"], credit or pick["credit"]
    local = os.path.join(OUT, "track.mp3")
    if music.startswith("http"):
        subprocess.run(["curl", "-sL", "--retry", "3", "-o", local, music], check=True)
    else:
        local = music
    drop_m, _period = E2.analyse(local)
    total, drop_v = DUR / FPS, T[3] / FPS
    off = drop_m - drop_v
    pre = max(0.0, -off)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0.0, off):.3f}", "-i", local, "-t", f"{total:.3f}",
                    "-af", f"adelay={int(pre * 1000)}|{int(pre * 1000)},afade=t=in:d=0.05,afade=t=out:st={total - 0.12:.2f}:d=0.12,"
                    "loudnorm=I=-13:TP=-1", "-ar", "44100", "-ac", "2", os.path.join(PUB, "music.wav")], check=True)
    props = {"dur": DUR, "t": T, "scene": L["scene"], "hook": L["hook"], "chat": L["chat"], "pov": L["pov"],
             "info": L["info"], "q": L["q"], "music": "music.wav"}
    json.dump(props, open(os.path.join(PUB, "props.json"), "w"), ensure_ascii=False, indent=1)
    # 26 Dec rule: search phrase in the title + first 2 description lines, real tags, only 2-3 hashtags
    desc = (L["desc"] + "\n\n" + "Comment your answer below 👇\n\n"
            "Source: NASA, " + L["source"] + "\n3D planet textures: Solar System Scope (CC BY 4.0)."
            + (f"\nMusic: {credit}\nMusic provided by NoCopyrightSounds" if credit else "")
            + "\n\n#space #astronomy #shorts")
    tags = L["tags"] + ["space facts", "planets", "solar system", "astronomy", "universe", "science", "shorts"]
    meta = {"n": "loop" + str(L["n"]), "title": L["title"][:100], "description": desc, "tags": list(dict.fromkeys(tags))[:18]}
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("loop", L["n"], "drop at", round(drop_m, 2), "s of track; props + meta written")


if __name__ == "__main__":
    main()
