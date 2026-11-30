#!/usr/bin/env python3
"""Islami Waqiat LONG videos (16:9, several minutes) for watch hours.

Free and without daily picture limits: Pixabay stock video (no people), maps drawn in code,
a soft white light (the only way the Prophet (pbuh) is ever shown), and text cards.
Voice: Gemini TTS (Charon) in a few big pieces, Microsoft Urdu voice as fallback.
Run:  python long/make_long.py long/ep01.json
Out:  out_long/video.mp4 (1080p), out_long/preview.mp4 (480p for Telegram), out_long/meta.json
"""
import asyncio, json, math, os, random, re, subprocess, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "out_long")
W, H, FPS = 1920, 1080, 25
PIXABAY = "https://pixabay.com/api/videos/"
UA = {"User-Agent": "IslamiWaqiatLong/1.0"}
BAD_TAGS = {"people", "person", "man", "woman", "men", "women", "girl", "boy", "child", "children", "kid",
            "crowd", "human", "face", "portrait", "city", "town", "street", "road", "car", "cars", "traffic",
            "urban", "skyscraper", "bridge", "airplane", "train", "tourist", "tourism", "couple", "family",
            "model", "fashion", "church", "temple", "statue", "cross", "christmas", "music", "dance", "party",
            "safari", "jeep", "rider", "riding", "mahout", "hand", "hands", "selfie"}


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip() or 0)


# ------------------------------------------------------------------ voice
def tts_pieces(texts):
    """Speak the scenes in a few big pieces (Gemini free limits are per request). Returns one audio per piece
    and the scene texts in each piece."""
    groups, cur = [], []
    for i, t in enumerate(texts):
        cur.append(i)
        if sum(len(texts[k]) for k in cur) > 1400:
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    files, gemini_ok = [], bool(os.environ.get("GEMINI_KEY"))
    for g, idx in enumerate(groups):
        text = " ".join(texts[k] for k in idx)
        path = os.path.join(OUT, f"voice{g}.wav")
        ok = False
        if gemini_ok:
            try:
                from gemini_tts import speak
                ok = speak(text, path)
            except Exception as e:  # noqa: BLE001
                print("gemini tts error", e, flush=True)
        if not ok:
            gemini_ok = False
            break
        files.append(path)
    if not gemini_ok:      # same voice for the whole film: redo everything with the Microsoft voice
        print("using Microsoft Urdu voice for the whole film", flush=True)
        import edge_tts
        files = []
        for g, idx in enumerate(groups):
            path = os.path.join(OUT, f"voice{g}.mp3")
            text = " ".join(texts[k] for k in idx)
            asyncio.run(edge_tts.Communicate(text, "ur-PK-AsadNeural", rate="-6%").save(path))
            files.append(path)
    return groups, files


# ------------------------------------------------------------------ visuals
def pixabay(queries, need, tag):
    key = os.environ.get("PIXABAY_KEY", "").strip()
    files, got = [], 0.0
    if not key:
        return files
    seen = set()
    for q in queries * 2:
        if got >= need:
            break
        try:
            u = PIXABAY + "?" + urllib.parse.urlencode({"key": key, "q": q, "safesearch": "true", "per_page": 30})
            hits = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()).get("hits", [])
        except Exception as e:  # noqa: BLE001
            print("pixabay error", e, flush=True); continue
        hits = [h for h in hits if h["id"] not in seen and h.get("duration", 0) >= 4
                and not (BAD_TAGS & {t.strip().lower() for t in h.get("tags", "").split(",")})]
        random.shuffle(hits)
        for h in hits[:2]:
            v = h.get("videos", {})
            src = (v.get("large") or {}).get("url") or (v.get("medium") or {}).get("url")
            if not src:
                continue
            fn = os.path.join(OUT, f"px_{tag}_{len(files)}.mp4")
            try:
                open(fn, "wb").write(urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=120).read())
            except Exception as e:  # noqa: BLE001
                print("download error", e); continue
            seen.add(h["id"]); files.append(fn); got += min(h["duration"], 8)
            print(f"clip '{q}' pixabay {h['id']}", flush=True)
            if got >= need:
                break
    return files


def clips_to_scene(files, d, out):
    """Cut clips into ~6 s shots, 16:9, slightly dark and warm, to fill d seconds."""
    shots, t, k = [], 0.0, 0
    if not files:
        return False
    while t < d - 0.05:
        f = files[k % len(files)]
        L = min(6.0, d - t, max(1.0, dur(f) - 0.2))
        start = 0 if k < len(files) else min(max(0, dur(f) - L - 0.1), 2.0)
        sp = os.path.join(OUT, f"shot_{os.path.basename(out)}_{k}.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.2f}", "-i", f, "-t", f"{L:.2f}", "-an",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
                    "eq=brightness=-0.06:saturation=0.85,colorbalance=rs=.05:bs=-.05,format=yuv420p",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", sp])
        shots.append(sp); t += L; k += 1
    concat(shots, out)
    return True


def concat(parts, out):
    lst = out + ".txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])


def still_to_scene(img, d, out, zoom=True):
    vf = (f"scale={W*2}:{H*2},zoompan=z='min(1+0.0004*on,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(d*FPS)+1}:s={W}x{H}:fps={FPS}"
          if zoom else f"scale={W}:{H},fps={FPS}")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img, "-t", f"{d:.2f}", "-vf", vf + ",format=yuv420p",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out])


def light_scene(d, out):
    """Soft white light, the only way the Prophet (pbuh) is shown."""
    from PIL import Image, ImageDraw, ImageFilter
    img = Image.new("RGB", (W, H), (6, 10, 22))
    glow = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(glow)
    for r in range(520, 0, -8):
        dr.ellipse([W/2-r, H/2-r, W/2+r, H/2+r], fill=int(255 * (1 - r/520) ** 2.2))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    white = Image.new("RGB", (W, H), (255, 250, 235))
    img = Image.composite(white, img, glow)
    p = os.path.join(OUT, "light.png"); img.save(p)
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", p, "-t", f"{d:.2f}",
         "-vf", f"fps={FPS},eq=brightness='0.03*sin(2*PI*t/5)':eval=frame,format=yuv420p",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out])


def card_scene(d, out, color=(8, 12, 20)):
    from PIL import Image
    p = os.path.join(OUT, f"card_{len(os.listdir(OUT))}.png")
    Image.new("RGB", (W, H), color).save(p)
    still_to_scene(p, d, out, zoom=False)


EXTENT = (33.0, 57.0, 11.0, 33.0)   # lon_min, lon_max, lat_min, lat_max (Arabia)


def base_map():
    p = os.path.join(OUT, "map.png")
    if os.path.exists(p):
        return p
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import cartopy.crs as ccrs
        import cartopy.feature as cf
        fig = plt.figure(figsize=(W/100, H/100), dpi=100)
        ax = fig.add_axes([0, 0, 1, 1], projection=ccrs.PlateCarree())
        ax.set_extent(EXTENT, crs=ccrs.PlateCarree())
        ax.add_feature(cf.OCEAN.with_scale("50m"), facecolor="#1d3b4f")
        ax.add_feature(cf.LAND.with_scale("50m"), facecolor="#c9a86a")
        ax.add_feature(cf.COASTLINE.with_scale("50m"), edgecolor="#6b4f2a", linewidth=1.2)
        ax.axis("off")
        fig.savefig(p, dpi=100); plt.close(fig)
    except Exception as e:  # noqa: BLE001
        print("cartopy map failed, plain parchment:", e, flush=True)
        from PIL import Image
        Image.new("RGB", (W, H), (201, 168, 106)).save(p)
    return p


def xy(lat, lon):
    return ((lon - EXTENT[0]) / (EXTENT[1] - EXTENT[0]) * W, (EXTENT[3] - lat) / (EXTENT[3] - EXTENT[2]) * H)


def map_scene(d, out, places, route):
    """Places: [[name, lat, lon]]; route: list of place names. The route line grows over the scene."""
    from PIL import Image, ImageDraw
    base = Image.open(base_map()).convert("RGB").resize((W, H))
    pos = {n: xy(la, lo) for n, la, lo in places}
    pts = [pos[n] for n in route]
    seg = [math.dist(pts[i], pts[i+1]) for i in range(len(pts)-1)]
    total = sum(seg) or 1
    n = max(2, int(d * 10))
    fdir = os.path.join(OUT, f"mapf_{os.path.basename(out)}"); os.makedirs(fdir, exist_ok=True)
    for f in range(n):
        im = base.copy(); dr = ImageDraw.Draw(im)
        for name, (x, y) in pos.items():
            dr.ellipse([x-12, y-12, x+12, y+12], fill=(120, 20, 20), outline=(255, 240, 200), width=3)
        want = total * min(1, f / (n * 0.8))
        acc, path = 0, [pts[0]]
        for i, s in enumerate(seg):
            if acc + s <= want:
                path.append(pts[i+1]); acc += s
            else:
                r = (want - acc) / s if s else 0
                path.append((pts[i][0] + (pts[i+1][0]-pts[i][0]) * r, pts[i][1] + (pts[i+1][1]-pts[i][1]) * r)); break
        if len(path) > 1:
            dr.line(path, fill=(150, 20, 20), width=9, joint="curve")
            x, y = path[-1]; dr.ellipse([x-16, y-16, x+16, y+16], fill=(230, 60, 40))
        im.save(os.path.join(fdir, f"{f:04d}.png"))
    run(["ffmpeg", "-y", "-v", "error", "-framerate", f"{n/d:.4f}", "-i", os.path.join(fdir, "%04d.png"),
         "-vf", f"fps={FPS},format=yuv420p", "-t", f"{d:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", out])
    return [(name, pos[name]) for name, _, _ in places]


# ------------------------------------------------------------------ subtitles
def ts(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"


def ass_file(entries, path):
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Sub,Noto Naskh Arabic,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,2,2,120,120,60,1\n"
            "Style: Chapter,Noto Naskh Arabic,96,&H0066D4FF,&H0066D4FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,5,3,5,100,100,0,1\n"
            "Style: Quran,Noto Naskh Arabic,72,&H00C8F0FF,&H00C8F0FF,&H00101010,&H00000000,1,0,0,0,100,100,0,0,1,4,2,5,140,140,0,1\n"
            "Style: Label,Noto Naskh Arabic,46,&H00FFFFFF,&H00FFFFFF,&H00202020,&H00000000,1,0,0,0,100,100,0,0,1,4,1,7,0,0,0,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    body = "".join(f"Dialogue: 0,{ts(a)},{ts(b)},{st},,0,0,0,,{tx}\n" for a, b, st, tx in entries)
    open(path, "w", encoding="utf-8").write(head + body)


def sub_lines(text, a, b):
    parts = [p.strip() for p in re.split(r"(?<=[۔؟!،])\s+", text) if p.strip()]
    lines = []
    for p in parts:
        words, cur = p.split(), ""
        for w in words:
            if len(cur) + len(w) > 46 and cur:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lines.append(cur)
    tot = sum(len(x) for x in lines) or 1
    out, t = [], a
    for x in lines:
        e = t + (b - a) * len(x) / tot
        out.append((t, e, "Sub", x)); t = e
    return out


# ------------------------------------------------------------------ main
def main(ep_path):
    os.makedirs(OUT, exist_ok=True)
    ep = json.load(open(ep_path, encoding="utf-8"))
    scenes = ep["scenes"]
    groups, voices = tts_pieces([s["text"] for s in scenes])
    # scene durations: split each voice piece by text length
    durs = [0.0] * len(scenes)
    for idx, vf in zip(groups, voices):
        L = dur(vf); tot = sum(len(scenes[k]["text"]) for k in idx)
        for k in idx:
            durs[k] = L * len(scenes[k]["text"]) / tot
    durs[-1] += 2.0
    narr = os.path.join(OUT, "narration.wav")
    lst = os.path.join(OUT, "voices.txt"); open(lst, "w").write("".join(f"file '{v}'\n" for v in voices))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "44100", "-ac", "2", narr])
    entries, parts, t = [], [], 0.0
    for i, (s, d) in enumerate(zip(scenes, durs)):
        out = os.path.join(OUT, f"scene{i:02d}.mp4")
        v = s.get("visual", {"type": "card"})
        kind = v.get("type")
        ok = False
        if kind == "pixabay":
            ok = clips_to_scene(pixabay(v["q"], d + 2, f"s{i}"), d, out)
        elif kind == "map":
            labels = map_scene(d, out, v["places"], v["route"]); ok = True
            for name, (x, y) in labels:
                entries.append((t, t + d, "Label", "{\\pos(%d,%d)}%s" % (x + 22, y - 30, name)))
        elif kind == "light":
            light_scene(d, out); ok = True
        if not ok:
            card_scene(d, out)
        parts.append(out)
        if s.get("chapter"):
            entries.append((t + 0.2, t + 3.4, "Chapter", "{\\fad(400,400)}" + s["chapter"]))
        if s.get("quran"):
            entries.append((t, t + d, "Quran", "{\\fad(500,500)}" + s["quran"].replace("\n", "\\N")))
        else:
            entries += sub_lines(s["text"], t + (3.4 if s.get("chapter") else 0), t + d)
        t += d
    total = t
    silent = os.path.join(OUT, "silent.mp4"); concat(parts, silent)
    ass = os.path.join(OUT, "subs.ass"); ass_file(entries, ass)
    bed = os.path.join(OUT, "bed.wav")
    try:
        os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)   # hum_bed keeps its download in ./out
        os.chdir(ROOT)
        from hum_bed import hum_bed
        hum_bed(total, bed)
    except Exception as e:  # noqa: BLE001
        print("no nasheed bed:", e); run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", f"{total}", "-i", "anullsrc=r=44100:cl=stereo", bed])
    logo = os.path.join(OUT, "logo.png")
    try:
        from logo import make_logo
        make_logo("islami", logo, size=150)
        lg = ["-i", logo]; ov = ";[v1][3:v]overlay=W-w-40:40[v]"; vin = "[v1]"
    except Exception as e:  # noqa: BLE001
        print("no logo:", e); lg, ov = [], ""
    video = os.path.join(OUT, "video.mp4")
    fc = f"[0:v]ass={ass}" + ("[v1]" + ov if lg else "[v]") + f";[1:a][2:a]amix=inputs=2:duration=first:weights='1 0.35'[a]"
    run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", narr, "-i", bed, *lg, "-filter_complex", fc,
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-b:a", "160k",
         "-t", f"{total:.2f}", "-movflags", "+faststart", video])
    run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", "scale=854:480", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "30", "-c:a", "aac", "-b:a", "96k", os.path.join(OUT, "preview.mp4")])
    meta = {"title": ep["title"], "description": ep["description"], "tags": ep.get("tags", []), "minutes": round(total/60, 1)}
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("done", meta, flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "ep01.json"))
