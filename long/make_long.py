#!/usr/bin/env python3
"""Islami Waqiat LONG videos, version 2: the picture always matches what is being said.

Every beat (1-2 sentences) has its own visual. Each picture or clip is CHECKED by a vision model
(Gemini, then Groq) before use: it must show what the beat needs and must not show faces, modern
city things, machines, vehicles, text or anything un-Islamic. A visual that fails is never used.

AI pictures are made with free sources (Cloudflare FLUX, Hugging Face Spaces) and SAVED in the repo
(long/assets/<episode>/), so free daily limits are used across several days: each run makes the
missing pictures it can, and the film is only built when every beat has a checked visual.
"""
import asyncio, base64, io, json, math, os, random, re, subprocess, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "out_long")
W, H, FPS = 1920, 1080, 25
UA = {"User-Agent": "IslamiWaqiatLong/2.0"}
STYLE = ("graphic novel illustration, cel-shaded comic style with bold black ink outlines and flat shading, "
         "warm sandy desert colours, pale teal sky, cinematic film composition, Arabia in the 6th-7th century, "
         "dramatic light, dust, no text, no letters. ")
RULES = ("Faces are never shown: every person wears a turban and a cloth veil over the face, or the face is in solid "
         "black shadow, or the person is seen from behind. Prefer close-ups of hands, weapons, feet and objects. "
         "No modern buildings, vehicles, machines, roads, power lines, writing or logos.")


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip() or 0)


# ------------------------------------------------------------------ the checker
def _gemini_vision(jpg, question):
    key = os.environ.get("GEMINI_KEY", "").strip()
    if not key:
        return None
    body = {"contents": [{"parts": [{"text": question},
                                    {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(jpg).decode()}}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    for model in ["gemini-flash-latest", "gemini-flash-lite-latest"]:
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                                         data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            out = json.loads(urllib.request.urlopen(req, timeout=90).read())
            txt = "".join(p.get("text", "") for p in out["candidates"][0]["content"]["parts"] if not p.get("thought"))
            return json.loads(re.sub(r"^```(json)?|```$", "", txt.strip()))
        except Exception as e:  # noqa: BLE001
            print("gemini vision", model, str(e)[:120], flush=True); time.sleep(4)
    return None


def _groq_vision(jpg, question):
    key = os.environ.get("GROQ_KEY", "").strip()
    if not key:
        return None
    for model in ["meta-llama/llama-4-scout-17b-16e-instruct", "meta-llama/llama-4-maverick-17b-128e-instruct"]:
        body = {"model": model, "temperature": 0, "response_format": {"type": "json_object"},
                "messages": [{"role": "user", "content": [
                    {"type": "text", "text": question},
                    {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(jpg).decode()}}]}]}
        try:
            req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}", **UA})
            return json.loads(json.loads(urllib.request.urlopen(req, timeout=90).read())["choices"][0]["message"]["content"])
        except Exception as e:  # noqa: BLE001
            print("groq vision", model, str(e)[:120], flush=True)
    return None


def check(jpg, need, allow_people=False, region=True):
    """True only if a vision model confirms the picture shows `need` and nothing forbidden."""
    from PIL import Image
    im = Image.open(io.BytesIO(jpg)).convert("RGB"); im.thumbnail((768, 768))
    b = io.BytesIO(); im.save(b, "JPEG", quality=85); jpg = b.getvalue()
    people = ("People are allowed only if every face is completely covered by cloth or hidden in shadow, or they are far away; "
              "any visible facial features (eyes, nose, mouth) are forbidden." if allow_people
              else "Any visible human facial features are forbidden.")
    q = (f"You check pictures for an Islamic history video. The picture MUST clearly show: {need}. {people} "
         "Also forbidden: modern cars, trucks, cranes, machines, garbage, power lines, modern city streets, "
         "crosses, statues, alcohol, immodest clothing, modern saddles or tourist decorations, text or watermarks. "
         + ("" if not region else "The place must look like dry Arabia or Yemen 1500 years ago (sand desert, bare rocky "
            "mountains, palm trees are fine); snow, cactus, pine forests, green meadows or jungle are forbidden. ") +
         'Answer JSON only: {"shows": true/false, "forbidden": true/false, "seen": "<5-10 words of what is in the picture>"}')
    for f in (_gemini_vision, _groq_vision):
        r = f(jpg, q)
        if r is not None:
            ok = bool(r.get("shows")) and not bool(r.get("forbidden"))
            print(f"  check '{need}': {'OK' if ok else 'REJECT'} ({r.get('seen')})", flush=True)
            return ok
    print("  check: no vision model answered -> REJECT (never use an unchecked picture)", flush=True)
    return False


def frame_of(video, at):
    return subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.2f}", "-i", video, "-frames:v", "1", "-f", "image2",
                           "-vcodec", "mjpeg", "pipe:1"], capture_output=True).stdout


# ------------------------------------------------------------------ picture makers (free)
def cf_image(prompt):
    A, T = os.environ.get("CF_ACCOUNT_ID", "").strip(), os.environ.get("CF_TOKEN", "").strip()
    if not (A and T):
        raise RuntimeError("no cloudflare key")
    import uuid
    for model in ["@cf/black-forest-labs/flux-2-klein-4b", "@cf/black-forest-labs/flux-2-klein-9b", "@cf/black-forest-labs/flux-1-schnell"]:
        try:
            if "flux-1" in model:
                req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{A}/ai/run/{model}",
                                             data=json.dumps({"prompt": prompt[:2000], "steps": 8}).encode(),
                                             headers={"Authorization": f"Bearer {T}", "Content-Type": "application/json"})
            else:
                b = uuid.uuid4().hex; body = b""
                for n, v in (("prompt", prompt[:2000]), ("width", "1280"), ("height", "720")):
                    body += f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
                body += f"--{b}--\r\n".encode()
                req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{A}/ai/run/{model}", data=body,
                                             headers={"Authorization": f"Bearer {T}", "Content-Type": f"multipart/form-data; boundary={b}"})
            out = json.loads(urllib.request.urlopen(req, timeout=180).read())
            print("  made by", model, flush=True)
            return base64.b64decode(out["result"]["image"])
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:150]; print("  ", model, e.code, msg, flush=True)
            if "daily free allocation" in msg:
                break
        except Exception as e:  # noqa: BLE001
            print("  ", model, e, flush=True)
    raise RuntimeError("cloudflare: no picture")


def hf_image(prompt):
    from gradio_client import Client
    from PIL import Image
    out = Client("black-forest-labs/FLUX.1-schnell", token=os.environ.get("HF_TOKEN", "").strip() or None).predict(
        prompt=prompt[:1500], width=1280, height=720, num_inference_steps=4, api_name="/infer")
    p = out[0] if isinstance(out, (list, tuple)) else out
    b = io.BytesIO(); Image.open(p).convert("RGB").save(b, "JPEG", quality=93)
    print("  made by Hugging Face FLUX schnell", flush=True)
    return b.getvalue()


KAGGLE_GEN = r"""
import subprocess, sys, json
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "diffusers>=0.30", "transformers", "accelerate", "safetensors"], check=False)
import torch
from diffusers import StableDiffusionXLPipeline, EulerDiscreteScheduler, UNet2DConditionModel
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file
JOBS = json.loads(%r)
base = "stabilityai/stable-diffusion-xl-base-1.0"
unet = UNet2DConditionModel.from_config(base, subfolder="unet").to("cuda", torch.float16)
unet.load_state_dict(load_file(hf_hub_download("ByteDance/SDXL-Lightning", "sdxl_lightning_8step_unet.safetensors"), device="cuda"))
pipe = StableDiffusionXLPipeline.from_pretrained(base, unet=unet, torch_dtype=torch.float16, variant="fp16").to("cuda")
pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
for name, prompt, seeds in JOBS:
    for k, seed in enumerate(seeds):
        g = torch.Generator("cuda").manual_seed(seed)
        img = pipe(prompt, num_inference_steps=8, guidance_scale=0, width=1344, height=768, generator=g).images[0]
        img.save(f"/kaggle/working/{name}_{k}.jpg", quality=92)
        print("made", name, k, flush=True)
"""


def kaggle_batch(jobs, workdir):
    """jobs: [(name, prompt)]. Runs OUR generator (SDXL-Lightning, open model) on Kaggle's free GPU and returns
    {name: [jpg bytes, ...]} with 3 versions per picture, so the checker can pick a good one."""
    if not os.environ.get("KAGGLE_API_TOKEN") or not jobs:
        return {}
    user = os.environ.get("KAGGLE_USERNAME", "masabkhattak").strip() or "masabkhattak"
    kid = f"{user}/islami-gen"
    kd = os.path.join(workdir, "kernel"); os.makedirs(kd, exist_ok=True)
    payload = json.dumps([[n, STYLE + p + " " + RULES, [random.randint(1, 10**6) for _ in range(6)]] for n, p in jobs])
    open(os.path.join(kd, "gen.py"), "w").write(KAGGLE_GEN % payload)
    json.dump({"id": kid, "title": "islami-gen", "code_file": "gen.py", "language": "python", "kernel_type": "script",
               "is_private": True, "enable_gpu": True, "machine_shape": "NvidiaTeslaT4", "enable_internet": True, "dataset_sources": [],
               "competition_sources": [], "kernel_sources": []}, open(os.path.join(kd, "kernel-metadata.json"), "w"))
    st = subprocess.run(["kaggle", "kernels", "status", kid], capture_output=True, text=True).stdout.lower()
    print("kaggle before push:", st.strip()[-80:], flush=True)
    if "queued" in st or "running" in st:
        print("an earlier Kaggle run is still waiting/running: wait for it instead of starting a new one", flush=True)
    elif "complete" in st and os.environ.get("KAGGLE_REUSE", "0") == "1":
        print("using the finished Kaggle run's pictures first", flush=True)
    else:
        p = subprocess.run(["kaggle", "kernels", "push", "-p", kd], capture_output=True, text=True)
        print("kaggle push:", p.stdout.strip()[-200:], p.stderr.strip()[-200:], flush=True)
        if p.returncode:
            return {}
    t0 = time.time(); status = ""
    while time.time() - t0 < 45 * 60:
        time.sleep(45)
        status = subprocess.run(["kaggle", "kernels", "status", kid], capture_output=True, text=True).stdout.lower()
        print("kaggle:", status.strip()[-80:], flush=True)
        if "complete" in status or "error" in status or "cancel" in status:
            break
    od = os.path.join(workdir, "kaggle_out"); os.makedirs(od, exist_ok=True)
    subprocess.run(["kaggle", "kernels", "output", kid, "-p", od], capture_output=True, text=True)
    got = {}
    for f in sorted(os.listdir(od)):
        m = re.match(r"(.+)_(\d)\.jpg$", f)
        if m:
            got.setdefault(m.group(1), []).append(open(os.path.join(od, f), "rb").read())
    print(f"kaggle made pictures for {len(got)} of {len(jobs)} beats", flush=True)
    if "error" in status and not got:
        log = subprocess.run(["kaggle", "kernels", "output", kid, "-p", od], capture_output=True, text=True)
        print("kaggle error; log files:", os.listdir(od), flush=True)
    return got


LIMITS = {"cf": False, "hf": False}


def ai_picture(prompt, need, path, tries=3):
    for _ in range(tries):
        for name, fn in (("cf", cf_image), ("hf", hf_image)):
            if LIMITS[name]:
                continue
            try:
                jpg = fn(STYLE + prompt + " " + RULES)
            except Exception as e:  # noqa: BLE001
                print("  ", name, "stopped:", str(e)[:150], flush=True); LIMITS[name] = True; continue
            if check(jpg, need, allow_people=True):
                open(path, "wb").write(jpg); return True
            break
        if all(LIMITS.values()):
            return False
    return False


def stock_clip(queries, must, need, path, allow_people=False, region=True):
    key = os.environ.get("PIXABAY_KEY", "").strip()
    if not key:
        return False
    for q in queries:
        try:
            u = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key, "q": q, "safesearch": "true", "per_page": 40})
            hits = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()).get("hits", [])
        except Exception as e:  # noqa: BLE001
            print("pixabay", e); continue
        for h in hits:
            tags = {t.strip().lower() for t in h.get("tags", "").split(",")}
            if h.get("duration", 0) < 5 or not any(m in " ".join(tags) for m in must):
                continue
            v = h.get("videos", {}); src = (v.get("medium") or {}).get("url") or (v.get("large") or {}).get("url")
            if not src:
                continue
            try:
                data = urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=120).read()
            except Exception:  # noqa: BLE001
                continue
            tmp = path + ".tmp.mp4"; open(tmp, "wb").write(data)
            d = dur(tmp)
            if all(check(frame_of(tmp, d * f), need, allow_people, region) for f in (0.2, 0.5, 0.8)):
                # keep it small for the repo: 1080p, at most 12 s, no sound
                run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-t", "12", "-an", "-vf",
                     f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                     "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", path])
                os.remove(tmp); print(f"  stock OK pixabay {h['id']} ({q}) {os.path.getsize(path)//1000000} MB", flush=True); return True
            os.remove(tmp)
    return False


# ------------------------------------------------------------------ voice and timing
def tts(groups_text):
    files, use_gemini = [], bool(os.environ.get("GEMINI_KEY"))
    for g, text in enumerate(groups_text):
        p = os.path.join(OUT, f"voice{g}.wav"); ok = False
        if use_gemini:
            try:
                from gemini_tts import speak
                ok = speak(text, p)
            except Exception as e:  # noqa: BLE001
                print("tts", e)
        if not ok:
            use_gemini = False; break
        files.append(p)
    if not use_gemini:
        import edge_tts
        files = []
        for g, text in enumerate(groups_text):
            p = os.path.join(OUT, f"voice{g}.mp3")
            asyncio.run(edge_tts.Communicate(text, "ur-PK-AsadNeural", rate="-6%").save(p)); files.append(p)
    return files


def silences(path):
    err = subprocess.run(["ffmpeg", "-i", path, "-af", "silencedetect=noise=-32dB:d=0.25", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return [(a + b) / 2 for a, b in zip(st, en)]


def beat_times(texts, audio):
    """Start/end of each beat inside one audio piece: estimate from text length, then snap to the nearest pause."""
    L = dur(audio); tot = sum(len(t) for t in texts); gaps = silences(audio)
    cuts, acc = [0.0], 0
    for t in texts[:-1]:
        acc += len(t); est = L * acc / tot
        near = [g for g in gaps if abs(g - est) < 2.5 and g > cuts[-1] + 1.0]
        cuts.append(min(near, key=lambda g: abs(g - est)) if near else est)
    cuts.append(L)
    return [(cuts[i], cuts[i + 1]) for i in range(len(texts))]


# ------------------------------------------------------------------ shots
def enc(args, out):
    run(["ffmpeg", "-y", "-v", "error", *args, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out])


def shot_from_image(img, d, out, k):
    """Tasveer par harkat. 14 Dec (Ep8 avg view 1:42): ek tasveer 4.5 s se lambi ho to usi tasveer ke
    2-3 hisson mein kaat do (zoom in, daayen pan, baayen pan) taake screen har ~4 s badle; zoom bhi tez."""
    n = max(1, round(d / 4.0)) if d > 4.5 else 1
    if n == 1:
        return _shot_move(img, d, out, k)
    parts, each = [], d / n
    for j in range(n):
        o = out.replace(".mp4", f"_{j}.mp4")
        _shot_move(img, each if j < n - 1 else d - each * (n - 1), o, k + j)
        parts.append(o)
    lst = out + ".txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(q)}'\n" for q in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])


def _shot_move(img, d, out, k):
    f = max(1, int(d * FPS))
    moves = ["z='min(1+0.0016*on,1.25)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
             "z=1.18:x='(iw-iw/zoom)*on/%d':y='ih/2-(ih/zoom/2)'" % f,
             "z='max(1.25-0.0016*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'",
             "z=1.18:x='(iw-iw/zoom)*(1-on/%d)':y='ih/2-(ih/zoom/2)'" % f]
    enc(["-loop", "1", "-i", img, "-t", f"{d:.2f}", "-vf",
         f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},zoompan={moves[k % 4]}:d={f+1}:s={W}x{H}:fps={FPS}"], out)


def shot_from_clip(clip, d, out):
    L = dur(clip); start = max(0.0, min(1.0, L - d - 0.1))
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},eq=brightness=-0.05:saturation=0.9"
    if L - start < d:
        vf += f",setpts={(L - start) / d:.3f}*PTS" if (L - start) / d > 0.6 else ",loop=-1:size=32767"
        vf = vf.replace(f",setpts={(L - start) / d:.3f}*PTS", f",setpts={d / (L - start):.3f}*PTS")
    enc(["-ss", f"{start:.2f}", "-i", clip, "-t", f"{d:.2f}", "-vf", vf], out)


def shot_light(d, out):
    from PIL import Image, ImageDraw, ImageFilter
    img = Image.new("RGB", (W, H), (6, 10, 22)); glow = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(glow)
    for r in range(520, 0, -8):
        dr.ellipse([W/2-r, H/2-r, W/2+r, H/2+r], fill=int(255 * (1 - r/520) ** 2.2))
    img = Image.composite(Image.new("RGB", (W, H), (255, 250, 235)), img, glow.filter(ImageFilter.GaussianBlur(40)))
    p = os.path.join(OUT, "light.png"); img.save(p)
    enc(["-loop", "1", "-i", p, "-t", f"{d:.2f}", "-vf", f"fps={FPS},eq=brightness='0.03*sin(2*PI*t/5)':eval=frame"], out)


def shot_card(d, out):
    from PIL import Image
    p = os.path.join(OUT, "card.png"); Image.new("RGB", (W, H), (8, 12, 20)).save(p)
    enc(["-loop", "1", "-i", p, "-t", f"{d:.2f}", "-vf", f"fps={FPS}"], out)


EXTENT = (33.0, 57.0, 11.0, 33.0)


def shot_map(d, out, places, route):
    from PIL import Image, ImageDraw
    p = os.path.join(OUT, "map.png")
    if not os.path.exists(p):
        try:
            import matplotlib; matplotlib.use("Agg")
            import matplotlib.pyplot as plt, cartopy.crs as ccrs, cartopy.feature as cf
            fig = plt.figure(figsize=(W/100, H/100), dpi=100); ax = fig.add_axes([0, 0, 1, 1], projection=ccrs.PlateCarree())
            ax.set_extent(EXTENT, crs=ccrs.PlateCarree())
            ax.add_feature(cf.OCEAN.with_scale("50m"), facecolor="#1d3b4f"); ax.add_feature(cf.LAND.with_scale("50m"), facecolor="#c9a86a")
            ax.add_feature(cf.COASTLINE.with_scale("50m"), edgecolor="#6b4f2a", linewidth=1.2); ax.axis("off")
            fig.savefig(p, dpi=100); plt.close(fig)
        except Exception as e:  # noqa: BLE001
            print("map base failed", e); Image.new("RGB", (W, H), (201, 168, 106)).save(p)
    base = Image.open(p).convert("RGB").resize((W, H))
    xy = lambda la, lo: ((lo - EXTENT[0]) / (EXTENT[1] - EXTENT[0]) * W, (EXTENT[3] - la) / (EXTENT[3] - EXTENT[2]) * H)
    pos = {n: xy(la, lo) for n, la, lo in places}; pts = [pos[n] for n in route]
    seg = [math.dist(pts[i], pts[i+1]) for i in range(len(pts)-1)]; total = sum(seg) or 1
    n = max(2, int(d * 10)); fd = out + "_f"; os.makedirs(fd, exist_ok=True)
    for f in range(n):
        im = base.copy(); dr = ImageDraw.Draw(im)
        for x, y in pos.values():
            dr.ellipse([x-12, y-12, x+12, y+12], fill=(120, 20, 20), outline=(255, 240, 200), width=3)
        want, acc, path = total * min(1, f / (n * 0.8)), 0, [pts[0]]
        for i, s in enumerate(seg):
            if acc + s <= want:
                path.append(pts[i+1]); acc += s
            else:
                r = (want - acc) / s if s else 0
                path.append((pts[i][0] + (pts[i+1][0]-pts[i][0]) * r, pts[i][1] + (pts[i+1][1]-pts[i][1]) * r)); break
        dr.line(path, fill=(150, 20, 20), width=9); x, y = path[-1]; dr.ellipse([x-16, y-16, x+16, y+16], fill=(230, 60, 40))
        im.save(os.path.join(fd, f"{f:04d}.png"))
    enc(["-framerate", f"{n/d:.4f}", "-i", os.path.join(fd, "%04d.png"), "-vf", f"fps={FPS}", "-t", f"{d:.2f}"], out)
    return pos


# ------------------------------------------------------------------ subtitles
def ts(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"


def sub_lines(text, a, b):
    lines = []
    for p in [p for p in re.split(r"(?<=[۔؟!،])\s+", text) if p.strip()]:
        cur = ""
        for w in p.split():
            if len(cur) + len(w) > 46 and cur:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lines.append(cur)
    tot = sum(len(x) for x in lines) or 1; out, t = [], a
    for x in lines:
        e = t + (b - a) * len(x) / tot; out.append((t, e, "Sub", x)); t = e
    return out


def write_ass(entries, path):
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Sub,Noto Naskh Arabic,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,2,2,120,120,60,1\n"
            "Style: Chapter,Noto Naskh Arabic,96,&H0066D4FF,&H0066D4FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,5,3,5,100,100,0,1\n"
            "Style: Quran,Noto Naskh Arabic,72,&H00C8F0FF,&H00C8F0FF,&H00101010,&H00000000,1,0,0,0,100,100,0,0,1,4,2,5,140,140,0,1\n"
            "Style: Label,Noto Naskh Arabic,46,&H00FFFFFF,&H00FFFFFF,&H00202020,&H00000000,1,0,0,0,100,100,0,0,1,4,1,7,0,0,0,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    open(path, "w", encoding="utf-8").write(head + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},{s},,0,0,0,,{t}\n" for a, b, s, t in entries))


# ------------------------------------------------------------------ main
def main(ep_path):
    os.makedirs(OUT, exist_ok=True)
    ep = json.load(open(ep_path, encoding="utf-8")); name = os.path.splitext(os.path.basename(ep_path))[0]
    assets = os.path.join(HERE, "assets", name); os.makedirs(assets, exist_ok=True)
    if os.path.exists(os.path.join(assets, "DONE")) and "--force" not in sys.argv and "--demo" not in sys.argv:
        print("episode already finished", flush=True)
        open(os.path.join(OUT, "status.txt"), "w").write("already done")
        return 0
    beats = [dict(b, scene=si, chapter=(s.get("chapter") if bi == 0 else None), quran=(s.get("quran") if bi == 0 else None))
             for si, s in enumerate(ep["scenes"]) for bi, b in enumerate(s["beats"])]
    # 1. visuals (saved in the repo; only missing ones are made)
    todo = [(f"b{i:02d}", b["visual"]["prompt"]) for i, b in enumerate(beats)
            if b["visual"]["type"] == "ai" and not os.path.exists(os.path.join(assets, f"b{i:02d}.jpg"))]
    if todo and "--demo" not in sys.argv:
        print(f"Kaggle: making {len(todo)} pictures with our own generator", flush=True)
        made = kaggle_batch(todo, OUT)
        for name, versions in made.items():
            i = int(name[1:]); need = beats[i]["visual"]["need"]
            for jpg in versions:
                if check(jpg, need, allow_people=True):
                    open(os.path.join(assets, name + ".jpg"), "wb").write(jpg); break
    missing = []
    for i, b in enumerate(beats):
        v = b["visual"]; kind = v["type"]
        if kind in ("ai", "stock"):
            ext = "jpg" if kind == "ai" else "mp4"; path = os.path.join(assets, f"b{i:02d}.{ext}"); b["file"] = path
            if os.path.exists(path):
                continue
            if "--demo" in sys.argv:
                missing.append(i); continue
            print(f"beat {i}: {v['need']}", flush=True)
            ok = False
            if kind == "stock":
                ok = stock_clip(v["q"], v["must"], v["need"], path, v.get("people", False), v.get("region", True))
                if not ok and v.get("prompt"):
                    path = b["file"] = os.path.join(assets, f"b{i:02d}.jpg"); kind = v["type"] = "ai"
            if kind == "ai" and not ok:
                ok = ai_picture(v["prompt"], v["need"], path)
            if not ok:
                missing.append(i)
    if missing and "--force" not in sys.argv and "--demo" not in sys.argv:
        print(f"NOT READY: {len(missing)} of {len(beats)} beats still need a checked picture: {missing}", flush=True)
        open(os.path.join(OUT, "status.txt"), "w").write(f"waiting {len(missing)}/{len(beats)}")
        return 2
    # 2. voice: one piece per scene group (few requests), beats timed by pauses
    groups, cur = [], []
    for i, b in enumerate(beats):
        cur.append(i)
        if sum(len(beats[k]["text"]) for k in cur) > 1300 and (i + 1 == len(beats) or beats[i + 1]["scene"] != b["scene"]):
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    voices = tts([" ".join(beats[k]["text"] for k in g) for g in groups])
    t0, times = 0.0, {}
    for g, vf in zip(groups, voices):
        for k, (a, e) in zip(g, beat_times([beats[k]["text"] for k in g], vf)):
            times[k] = (t0 + a, t0 + e)
        t0 += dur(vf)
    total = t0 + 2.0; times[len(beats) - 1] = (times[len(beats) - 1][0], total)
    # 3. shots
    parts, entries = [], []
    for i, b in enumerate(beats):
        a, e = times[i]; d = e - a; out = os.path.join(OUT, f"shot{i:02d}.mp4"); v = b["visual"]
        if v["type"] == "ai" and os.path.exists(b.get("file", "")):
            shot_from_image(b["file"], d, out, i)
        elif v["type"] == "stock" and os.path.exists(b.get("file", "")):
            shot_from_clip(b["file"], d, out)
        elif v["type"] == "map":
            pos = shot_map(d, out, v["places"], v["route"])
            entries += [(a, e, "Label", "{\\pos(%d,%d)}%s" % (x + 22, y - 30, n)) for n, (x, y) in pos.items()]
        elif v["type"] == "light":
            shot_light(d, out)
        else:
            shot_card(d, out)
        parts.append(out)
        if b.get("chapter"):
            entries.append((a + 0.2, a + 3.4, "Chapter", "{\\fad(400,400)}" + b["chapter"]))
        if b.get("quran"):
            entries.append((a, e, "Quran", "{\\fad(500,500)}" + b["quran"].replace("\n", "\\N")))
        else:
            entries += sub_lines(b["text"], a + (3.4 if b.get("chapter") else 0), e)
    lst = os.path.join(OUT, "shots.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    silent = os.path.join(OUT, "silent.mp4"); run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    narr = os.path.join(OUT, "narration.wav"); vl = os.path.join(OUT, "voices.txt"); open(vl, "w").write("".join(f"file '{v}'\n" for v in voices))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", vl, "-ar", "44100", "-ac", "2", narr])
    ass = os.path.join(OUT, "subs.ass"); write_ass(entries, ass)
    bed = os.path.join(OUT, "bed.wav")
    try:
        os.makedirs(os.path.join(ROOT, "out"), exist_ok=True); os.chdir(ROOT)
        from hum_bed import hum_bed
        hum_bed(total, bed)
    except Exception as e:  # noqa: BLE001
        print("no nasheed", e); run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", f"{total}", "-i", "anullsrc=r=44100:cl=stereo", bed])
    logo = os.path.join(OUT, "logo.png")
    from logo import make_logo
    make_logo("islami", logo, size=150)
    video = os.path.join(OUT, "video.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", narr, "-i", bed, "-i", logo, "-filter_complex",
         f"[0:v]ass={ass}[v1];[v1][3:v]overlay=W-w-40:40[v];[1:a][2:a]amix=inputs=2:duration=first:weights='1 0.35'[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-b:a", "160k",
         "-t", f"{total:.2f}", "-movflags", "+faststart", video])
    run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", "scale=854:480", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
         "-c:a", "aac", "-b:a", "96k", os.path.join(OUT, "preview.mp4")])
    meta = {"title": ep["title"], "description": ep["description"], "tags": ep.get("tags", []), "minutes": round(total / 60, 1)}
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(OUT, "status.txt"), "w").write("done")
    if "--demo" not in sys.argv:
        open(os.path.join(assets, "DONE"), "w").write("done")
    print("done", meta["minutes"], "min", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(next((a for a in sys.argv[1:] if a.endswith(".json")), os.path.join(HERE, "ep01.json"))))
