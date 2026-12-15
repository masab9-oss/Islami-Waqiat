"""Lambi Seerah qist ka shuru wala hook kaat kar vertical Short banao (Gemini/TTS nahi).

Agli qist = "seerah" release ka epNN.mp4 jo long/shorts_cut.json mein nahi.
Output: out/video.mp4 + out/meta.json (make.py jaisa). Koi nayi qist na ho to exit 1,
taake make.yml normal make.py chala de.
Usage: python long/ep_short.py [start_sec] [length_sec]
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DONE = os.environ.get("SHORTS_DONE") or os.path.join(HERE, "shorts_cut.json")  # fb_reels.yml apni list deta hai
YT = os.path.join(HERE, "youtube.json")
START = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
LEN = float(sys.argv[2]) if len(sys.argv) > 2 else 45.0
END_TXT = 5.0  # aakhri itne second "poori video" wali line

NAMES = {"01": ("Ashab-ul-Feel Ka Waqia", "AshabulFeel"),
         "02": ("Nabi ﷺ Ka Bachpan", "ProphetMuhammad")}


def sh(*a, **k):
    return subprocess.run(a, check=True, text=True, capture_output=True, **k).stdout


def main():
    done = json.load(open(DONE)) if os.path.exists(DONE) else []
    assets = json.loads(sh("gh", "release", "view", "seerah", "--json", "assets"))["assets"]
    eps = sorted(m.group(1) for a in assets if (m := re.fullmatch(r"ep(\d+)\.mp4", a["name"])))
    # Short sirf us qist ka jo YouTube par aa chuki (taake description mein us ka link ho)
    on_yt = (json.load(open(YT)).get("episodes", {}) if os.path.exists(YT) else {})
    todo = [e for e in eps if e not in done and e in on_yt]
    if not todo:
        print("Koi nayi qist nahi jis ka Short bane.")
        sys.exit(1)
    ep = todo[0]
    os.makedirs("out", exist_ok=True)
    sh("gh", "release", "download", "seerah", "-p", f"ep{ep}.mp4", "-D", "out", "--clobber")
    src = f"out/ep{ep}.mp4"
    font = sh("fc-match", "-f", "%{file}", "Noto Sans:bold").strip()
    t0 = LEN - END_TXT
    epj0 = os.path.join(HERE, f"ep{ep}.json")
    hook0 = json.load(open(epj0, encoding="utf-8")).get("short_title") if os.path.exists(epj0) else None
    if os.environ.get("FB_REEL"):
        # 15 Dec: Facebook Reel = poori 9:16 jaisi: tasveer bari (zoom), upar bara sawal, pehla kala second chhor do
        st = START if START > 0 else 1.2
        if START > 0:   # 2nd Reel: beech ka hissa, jumla tootne se bachne ke liye qareebi khamoshi par shuru
            try:
                r = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(START - 15), "-t", "30", "-i", src, "-vn",
                                    "-af", "silencedetect=n=-35dB:d=0.35", "-f", "null", "-"], capture_output=True, text=True)
                ends = [START - 15 + float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
                if ends:
                    st = min(ends, key=lambda t: abs(t - START))
            except Exception:
                pass
        hk = (hook0 or f"Seerat un Nabi Qist {int(ep)}") if START <= 0 else f"Seerat un Nabi Qist {int(ep)} - Agla Hissa"
        hk = hk.replace("'", "").replace(":", " ").replace("%", "")
        words, lines, cur = hk.split(), [], ""
        for w_ in words:
            if len(cur) + len(w_) + 1 > 26 and cur:
                lines.append(cur); cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lines.append(cur)
        txt = "".join(
            f"drawtext=fontfile='{font}':text='{l}':fontsize=76:fontcolor=yellow:x=(w-text_w)/2:y={250 + i * 96}:borderw=6:bordercolor=black,"
            for i, l in enumerate(lines[:3]))
        vf = (
            "[0:v]split[a][b];"
            "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.2[bg];"
            "[b]scale=1600:-2,crop=1080:ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+60,"
            + txt +
            f"drawtext=fontfile='{font}':text='Seerat un Nabi  -  Qist {int(ep)}':fontsize=46:fontcolor=white:"
            "x=(w-text_w)/2:y=150:borderw=4:bordercolor=black,"
            f"drawtext=fontfile='{font}':text='Poori video YouTube par':fontsize=64:fontcolor=yellow:"
            f"x=(w-text_w)/2:y=1560:borderw=5:bordercolor=black:enable='gte(t,{t0})'"
        )
        sh("ffmpeg", "-y", "-v", "error", "-ss", str(st), "-t", str(LEN), "-i", src,
           "-filter_complex", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
           "-c:a", "aac", "-b:a", "128k", "-af", f"afade=t=out:st={LEN - 1.5}:d=1.5",
           "-movflags", "+faststart", "out/video.mp4")
    vf = (
        "[0:v]split[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.15[bg];"
        "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
        f"drawtext=fontfile='{font}':text='Seerat un Nabi  -  Qist {int(ep)}':fontsize=62:fontcolor=white:"
        "x=(w-text_w)/2:y=300:borderw=4:bordercolor=black,"
        f"drawtext=fontfile='{font}':text='Poori video channel par dekhein':fontsize=64:fontcolor=yellow:"
        f"x=(w-text_w)/2:y=1500:borderw=5:bordercolor=black:enable='gte(t,{t0})'"
    )
    if not os.environ.get("FB_REEL"):
      sh("ffmpeg", "-y", "-v", "error", "-ss", str(START), "-t", str(LEN), "-i", src,
       "-filter_complex", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
       "-c:a", "aac", "-b:a", "128k", "-af", f"afade=t=out:st={LEN - 1.5}:d=1.5",
       "-movflags", "+faststart", "out/video.mp4")
    os.remove(src)
    name, tag = NAMES.get(ep, (f"Seerat un Nabi Qist {int(ep)}", "Seerah"))
    # Naye dekhne walon ke liye sawal wala title ("Qist N" ka un ke liye koi matlab nahi)
    epj = os.path.join(HERE, f"ep{ep}.json")
    hook = json.load(open(epj, encoding="utf-8")).get("short_title") if os.path.exists(epj) else None
    vid = (json.load(open(YT)).get("episodes", {}) if os.path.exists(YT) else {}).get(ep)
    pl = json.load(open(YT)).get("playlist") if os.path.exists(YT) else None
    link = f"https://youtu.be/{vid}" if vid else "Islami Waqiat channel par"
    desc = (f"▶ Poori video ({name}, Seerat un Nabi ﷺ qist {int(ep)}): {link}\n"
            + (f"▶ Poori Seerah series: https://www.youtube.com/playlist?list={pl}\n" if pl else "")
            + f"\n#Shorts #SeeratUnNabi #{tag} #IslamicStory #IslamiWaqiat")
    title = f"{hook} | سیرت النبی ﷺ | Seerat un Nabi #Shorts" if hook else f"{name} | Seerat un Nabi ﷺ Qist {int(ep)} #Shorts"
    meta = {"title": title[:95],
            "description": desc,
            "tags": ["seerat un nabi", "seerah", "islamic stories in urdu", "islami waqiat", "shorts"],
            "source": f"Seerat un Nabi qist {int(ep)} (lambi video ka hissa)",
            "long_video": vid, "episode": ep}
    json.dump(meta, open("out/meta.json", "w"), ensure_ascii=False, indent=2)
    json.dump(done + [ep], open(DONE, "w"))
    print("Short ready from ep", ep)


if __name__ == "__main__":
    main()
