#!/usr/bin/env python3
"""Build a long episode from Masab's own Flow pictures/clips in library/clips.

long/<ep>_map.json says which library file goes on which beat (1-based beat numbers).
Stills get a slow, eased camera move (zoom / pan), soft drifting sand-dust, paper grain and
a vignette, so they feel alive in the matte ink style. Clips are used without their audio.
Voice (Gemini Charon), subtitles, map, Surah card, nasheed and logo come from make_long.py.
"""
import json, math, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import make_long as M

W, H, FPS = M.W, M.H, M.FPS
DUST = os.path.join(M.OUT, "dust.mp4")


def make_dust(seconds=12):
    """A seamless loop of soft warm sand specks drifting right and slightly up (black background, for screen blend)."""
    if os.path.exists(DUST):
        return DUST
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(7); n = int(seconds * FPS); fd = DUST + "_f"; os.makedirs(fd, exist_ok=True)
    pts = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.2, 4.5), rnd.uniform(0.25, 1.0), rnd.uniform(0, 6.28))
           for _ in range(140)]
    for f in range(n):
        t = f / n
        im = Image.new("RGB", (W // 2, H // 2), 0); dr = ImageDraw.Draw(im)
        for x, y, r, sp, ph in pts:
            px = (x + t * W * sp) % W; py = (y - t * H * 0.25 * sp + 18 * math.sin(2 * math.pi * t * 2 + ph)) % H
            a = int(150 * (0.5 + 0.5 * math.sin(2 * math.pi * t + ph)))
            dr.ellipse([px / 2 - r, py / 2 - r, px / 2 + r, py / 2 + r], fill=(a, int(a * 0.85), int(a * 0.62)))
        im.filter(ImageFilter.GaussianBlur(1.6)).save(os.path.join(fd, f"{f:04d}.png"))
    M.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(fd, "%04d.png"),
           "-vf", f"scale={W}:{H}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", DUST])
    return DUST


LOOK = "eq=saturation=0.92:contrast=1.03,noise=alls=7:allf=t,vignette=PI/5"


def shot_from_image(img, d, out, k):
    """Eased Ken Burns move + dust + grain."""
    n = max(2, int(d * FPS) + 1); e = f"(0.5-0.5*cos(PI*on/{n}))"   # ease in-out 0..1
    moves = [f"z='1.0+0.10*{e}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
             f"z='1.10-0.10*{e}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
             f"z=1.10:x='(iw-iw/zoom)*{e}':y='(ih-ih/zoom)*0.5'",
             f"z=1.10:x='(iw-iw/zoom)*(1-{e})':y='(ih-ih/zoom)*0.5'",
             f"z='1.04+0.06*{e}':x='(iw-iw/zoom)*(0.3+0.4*{e})':y='(ih-ih/zoom)*(0.6-0.2*{e})'"]
    dust = make_dust(); off = (k * 2.3) % 10
    M.enc(["-loop", "1", "-i", img, "-stream_loop", "-1", "-ss", f"{off:.2f}", "-i", dust, "-t", f"{d:.2f}",
           "-filter_complex",
           f"[0:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
           f"zoompan={moves[k % len(moves)]}:d={n}:s={W}x{H}:fps={FPS},setsar=1,format=gbrp[bg];"
           f"[1:v]fps={FPS},format=gbrp,setsar=1[du];"
           f"[bg][du]blend=all_mode=screen:all_opacity=0.6,format=yuv420p,{LOOK},fade=t=in:d=0.3,fade=t=out:st={max(0, d-0.3):.2f}:d=0.3"], out)


def shot_from_clip(clip, d, out):
    M._shot_from_clip_orig(clip, d, out + ".raw.mp4")
    M.enc(["-i", out + ".raw.mp4", "-vf", LOOK], out); os.remove(out + ".raw.mp4")


def tts_charon_only(groups_text):
    """Only Gemini Charon. If it fails, stop: never fall back to another voice."""
    from gemini_tts import speak
    os.environ["GEMINI_VOICE"] = "Charon"
    files = []
    for g, text in enumerate(groups_text):
        p = os.path.join(M.OUT, f"voice{g}.wav")
        if not speak(text, p, voice="Charon"):
            raise SystemExit(f"Gemini Charon voice failed on part {g + 1}; stopping (no other voice is used).")
        files.append(p)
    return files


def write_ass(entries, path):
    """Same subtitles, but the Surah card text is large dark ink on the parchment."""
    M._write_ass_orig(entries, path)
    t = open(path, encoding="utf-8").read()
    t = t.replace("Style: Quran,Noto Naskh Arabic,72,&H00C8F0FF,&H00C8F0FF,&H00101010,&H00000000,1,0,0,0,100,100,0,0,1,4,2,",
                  "Style: Quran,Noto Naskh Arabic,92,&H001A2433,&H001A2433,&H00C8E0EC,&H00000000,1,0,0,0,100,100,0,0,1,2,0,")
    open(path, "w", encoding="utf-8").write(t)


def main(ep_path):
    name = os.path.splitext(os.path.basename(ep_path))[0]
    mp = json.load(open(os.path.join(HERE, f"{name}_map.json")))
    assets = os.path.join(HERE, "assets", name); os.makedirs(assets, exist_ok=True)
    ep = json.load(open(ep_path, encoding="utf-8"))
    beats = [b for s in ep["scenes"] for b in s["beats"]]
    for i, b in enumerate(beats):          # put the chosen library file where make_long.py looks for it
        src = mp.get(str(i + 1)); crop = None
        if not src or b["visual"]["type"] == "map":
            continue
        if isinstance(src, dict):
            src, crop = src["src"], src.get("crop")
        src = os.path.join(ROOT, src); ext = "mp4" if src.endswith(".mp4") else "jpg"
        b["visual"]["type"] = "stock" if ext == "mp4" else "ai"
        dst = os.path.join(assets, f"b{i:02d}.{ext}")
        if ext == "jpg":
            from PIL import Image
            im = Image.open(src).convert("RGB")
            if crop:
                w, h = im.size; x, y, cw, ch = crop
                im = im.crop((int(x * w), int(y * h), int((x + cw) * w), int((y + ch) * h)))
            im.save(dst, quality=94)
        else:
            subprocess.run(["cp", src, dst], check=True)
    os.makedirs(M.OUT, exist_ok=True); tmp = os.path.join(M.OUT, os.path.basename(ep_path))
    json.dump(ep, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
    M._shot_from_clip_orig = M.shot_from_clip
    M.shot_from_image, M.shot_from_clip = shot_from_image, shot_from_clip
    M.tts = tts_charon_only
    M._write_ass_orig = M.write_ass; M.write_ass = write_ass
    sys.argv += ["--force"]
    return M.main(tmp)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
