"""Build-in-seconds demo: one fixed camera, the same driveway, the work moving forward step by step.
Pictures from Gemini (each new picture is an edit of the previous one so the scene stays the same),
joined with soft cross-fades into a 9:16 Short. DEMO: sent to Telegram only."""
import base64, json, os, subprocess, sys, time, urllib.parse, urllib.request

KEY = os.environ["GEMINI_KEY"]
TG, CHAT = os.environ["TELEGRAM_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
API = "https://generativelanguage.googleapis.com/v1beta"
W, H, HOLD, FADE = 1080, 1920, 3.2, 0.6

BASE = ("Photorealistic vertical 9:16 photo from a high, fixed drone camera looking down at the front driveway of a "
        "red-brick semi-detached British house on a sunny day. Low brick wall in the foreground, wooden fences on both "
        "sides. One builder: bearded man, white t-shirt, black work overalls, black cap.")
STEPS = [
    "Cracked old concrete driveway with an old beige hatchback car parked on it. No builder yet.",
    "Keep the exact same camera, house and framing. The car is gone. The builder breaks the concrete with a jackhammer; a pile of broken concrete rubble.",
    "Keep the exact same camera, house and framing. All concrete removed; bare brown soil; the builder pushes a wheelbarrow of rubble.",
    "Keep the exact same camera, house and framing. A deep rectangular pit is dug where the driveway was; the builder stands inside it with a shovel.",
    "Keep the exact same camera, house and framing. Timber formwork lines the pit walls and wooden beams span across it; stacked timber nearby.",
    "Keep the exact same camera, house and framing. Steel rebar mesh covers the bottom of the pit; the builder kneels tying the rebar.",
    "Keep the exact same camera, house and framing. Fresh grey concrete walls and floor poured in the pit; the builder smooths it with a trowel.",
    "Keep the exact same camera, house and framing. The pit is covered with a flat roof of OSB boards, with one rectangular glass skylight opening.",
    "Keep the exact same camera, house and framing. Black waterproof membrane covers the whole roof; the skylight glass stays visible.",
    "Keep the exact same camera, house and framing. A layer of grey gravel is spread over the membrane; the skylight stays visible.",
    "Keep the exact same camera, house and framing. Modern grey stone paving slabs are laid over everything; the builder sweeps; the skylight is set flush in the paving.",
    "Keep the exact same camera, house and framing. Finished: the beige hatchback is parked back on the beautiful new paved driveway, the glass skylight shining next to it. No builder.",
]
REVEAL = ("Photorealistic vertical 9:16 photo inside the finished secret basement under the driveway: warm hanging lights, "
          "wooden beam ceiling with a glass skylight letting in sunlight, cosy sofa, rug, shelves. Cinematic, no people.")


def models():
    data = json.loads(urllib.request.urlopen(f"{API}/models?key={KEY}&pageSize=200", timeout=60).read())
    names = [m["name"].split("/")[-1] for m in data.get("models", [])
             if "image" in m["name"] and "generateContent" in m.get("supportedGenerationMethods", [])]
    pref = ["gemini-2.5-flash-image", "gemini-3.1-flash-image-preview", "gemini-2.5-flash-image-preview"]
    return [m for m in pref if m in names] + [m for m in names if m not in pref]


def gen(model, text, prev=None):
    parts = [{"text": text}]
    if prev:
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(open(prev, "rb").read()).decode()}})
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "9:16"}}}
    for a in range(2):
        try:
            req = urllib.request.Request(f"{API}/models/{model}:generateContent?key={KEY}",
                                         data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            out = json.loads(urllib.request.urlopen(req, timeout=90).read())
            for p in out["candidates"][0]["content"]["parts"]:
                d = p.get("inlineData") or p.get("inline_data")
                if d:
                    return base64.b64decode(d["data"])
            raise RuntimeError("no image in reply")
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            print(model, e.code, msg)
            if e.code in (400, 403, 404):
                raise
            time.sleep(15)
        except Exception as e:  # noqa: BLE001
            print(model, "err", e); time.sleep(10)
    raise RuntimeError("gave up")


def pollinations(text, seed=7):
    """Free backup: no key needed."""
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(text[:1500]) + "?" +
           urllib.parse.urlencode({"width": W, "height": H, "seed": seed, "model": "flux", "nologo": "true"}))
    for a in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=180).read()
            if len(data) > 20000:
                return data
        except Exception as e:  # noqa: BLE001
            print("pollinations err", e)
        time.sleep(15 * (a + 1))
    raise RuntimeError("pollinations gave up")


CF_ID, CF_TOKEN = os.environ.get("CF_ACCOUNT_ID", "").strip(), os.environ.get("CF_TOKEN", "").strip()


def cloudflare(text, seed=7):
    """Free daily Cloudflare Workers AI (FLUX schnell)."""
    if not (CF_ID and CF_TOKEN):
        raise RuntimeError("no Cloudflare key")
    req = urllib.request.Request(
        f"https://api.cloudflare.com/client/v4/accounts/{CF_ID}/ai/run/@cf/black-forest-labs/flux-1-schnell",
        data=json.dumps({"prompt": text[:2000], "steps": 8, "seed": seed}).encode(),
        headers={"Authorization": f"Bearer {CF_TOKEN}", "Content-Type": "application/json"})
    out = json.loads(urllib.request.urlopen(req, timeout=120).read())
    return base64.b64decode(out["result"]["image"])


def cf_flux2(text, prev=None, models=("@cf/black-forest-labs/flux-2-klein-9b", "@cf/black-forest-labs/flux-2-klein-4b",
                                        "@cf/black-forest-labs/flux-2-dev")):
    """Cloudflare FLUX.2: makes a picture, or edits the previous one (same scene, next step)."""
    import uuid
    for model in models:
        b = uuid.uuid4().hex
        parts = [("prompt", None, text[:2000].encode()), ("width", None, b"720"), ("height", None, b"1280")]
        if prev:
            parts.append(("input_image_0", "prev.jpg", open(prev, "rb").read()))
        body = b""
        for name, fn, v in parts:
            body += f"--{b}\r\nContent-Disposition: form-data; name=\"{name}\"".encode()
            body += (f"; filename=\"{fn}\"\r\nContent-Type: image/jpeg".encode() if fn else b"") + b"\r\n\r\n" + v + b"\r\n"
        body += f"--{b}--\r\n".encode()
        req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{CF_ID}/ai/run/{model}", data=body,
                                     headers={"Authorization": f"Bearer {CF_TOKEN}", "Content-Type": f"multipart/form-data; boundary={b}"})
        try:
            out = json.loads(urllib.request.urlopen(req, timeout=180).read())
            print("picture by", model, flush=True)
            return base64.b64decode(out["result"]["image"])
        except urllib.error.HTTPError as e:
            print(model, e.code, e.read().decode(errors="replace")[:200], flush=True)
        except Exception as e:  # noqa: BLE001
            print(model, "err", e, flush=True)
    raise RuntimeError("cloudflare flux2 failed")


def hf_space(text, prev=None):
    """Free Hugging Face Spaces: FLUX schnell for a new picture, FLUX Kontext to edit the previous one."""
    from gradio_client import Client, handle_file
    from PIL import Image
    tok = os.environ.get("HF_TOKEN", "").strip() or None
    if prev:
        out = Client("black-forest-labs/FLUX.1-Kontext-Dev", token=tok).predict(
            input_image=handle_file(prev), prompt=text[:1500], api_name="/infer")
    else:
        out = Client("black-forest-labs/FLUX.1-schnell", token=tok).predict(
            prompt=text[:1500], width=720, height=1280, num_inference_steps=4, api_name="/infer")
    path = out[0] if isinstance(out, (list, tuple)) else out
    import io
    buf = io.BytesIO(); Image.open(path).convert("RGB").save(buf, "JPEG", quality=93)
    print("picture by Hugging Face", "Kontext" if prev else "schnell", flush=True)
    return buf.getvalue()


def any_picture(text, prev=None):
    """Cloudflare FLUX.2 first, then free Hugging Face Spaces."""
    try:
        return cf_flux2(text, prev)
    except Exception as e:  # noqa: BLE001
        print("cloudflare failed:", e, flush=True)
    return hf_space(text, prev)


def picture(model, text, prev=None):
    """Gemini (keeps the same scene) -> Cloudflare -> Pollinations."""
    if model:
        try:
            return gen(model, text, prev), model
        except Exception as e:  # noqa: BLE001
            print("gemini failed:", e, flush=True)
    try:
        return cloudflare(text), "cloudflare"
    except Exception as e:  # noqa: BLE001
        print("cloudflare failed:", e, flush=True)
    return pollinations(text), "pollinations"


def _old_picture(model, text, prev=None):
    """Gemini first (keeps the same scene); if it is busy or blocked, Pollinations."""
    if model:
        try:
            return gen(model, text, prev), model
        except Exception as e:  # noqa: BLE001
            print("gemini failed, using pollinations:", e)
    return pollinations(text), "pollinations"


def tg(text, video=None):
    if video:
        subprocess.run(["curl", "-s", "-o", "/dev/null", f"https://api.telegram.org/bot{TG}/sendVideo",
                        "--form-string", f"chat_id={CHAT}", "--form-string", "supports_streaming=true",
                        "--form-string", f"caption={text}", "-F", f"video=@{video}"], check=False)
    else:
        subprocess.run(["curl", "-s", "-o", "/dev/null", f"https://api.telegram.org/bot{TG}/sendMessage",
                        "--form-string", f"chat_id={CHAT}", "--form-string", f"text={text}"], check=False)


def main():
    os.makedirs("frames", exist_ok=True)
    frames, prev = [], None
    for i, s in enumerate(STEPS):
        path = f"frames/{i:02d}.jpg"
        text = (BASE + " " + s) if i == 0 else (s + " Keep everything else in the picture exactly the same.")
        try:
            data = any_picture(text, prev)
        except Exception as e:  # noqa: BLE001  free limits used up: make the video from what we have
            print("stopping pictures:", e, flush=True)
            break
        open(path, "wb").write(data)
        frames.append(path); prev = path
    if len(frames) < 5:
        tg(f"Build demo: aaj ki free tasveer had khatam, sirf {len(frames)} tasveerein bani. Kal dobara."); sys.exit(1)
    model = "Cloudflare FLUX.2 / Hugging Face"
    try:
        path = "frames/99.jpg"; open(path, "wb").write(any_picture(REVEAL)); frames.append(path)
    except Exception as e:  # noqa: BLE001
        print("no reveal picture:", e, flush=True)
    # make the video: every picture held HOLD s, soft cross-fade between them
    ins, filt, n = [], [], len(frames)
    for i, f in enumerate(frames):
        d = HOLD + FADE + (2.5 if i == n - 1 else 0)
        ins += ["-loop", "1", "-t", f"{d}", "-i", f]
        filt.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30,format=yuv420p[v{i}]")
    last, off = "v0", 0.0
    for i in range(1, n):
        off += HOLD
        filt.append(f"[{last}][v{i}]xfade=transition=fade:duration={FADE}:offset={off:.2f}[x{i}]")
        last = f"x{i}"
    total = HOLD * n + FADE + 2.5
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    filt.append(f"[{last}]drawtext=fontfile={font}:text='I turned my driveway':fontsize=78:fontcolor=white:borderw=6:"
                f"x=(w-tw)/2:y=260:enable='lt(t,3)',drawtext=fontfile={font}:text='into a SECRET BASEMENT':fontsize=78:"
                f"fontcolor=yellow:borderw=6:x=(w-tw)/2:y=360:enable='lt(t,3)'[v]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-f", "lavfi", "-t", f"{total}",
                    "-i", "anoisesrc=c=brown:a=0.04:r=44100", "-filter_complex", ";".join(filt),
                    "-map", "[v]", "-map", f"{n}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-c:a", "aac", "-t", f"{total}", "-movflags", "+faststart", "build.mp4"], check=True)
    tg(f"DEMO: Carpenter/Build Short (basement). Model: {model}. Sirf Telegram par, kahin post nahi hui.", "build.mp4")
    print("sent")


if __name__ == "__main__":
    main()
