"""Pictures + voice lines for a 'Janwaron ki Adalat' video (makes only what is missing).
    python kahani/adalat/assets.py kahani/adalat/machhar.json
Free limits are shared with the daily channels, so voice calls are capped per run (MAX_TTS) and use the 2.5 model
first (the daily channels use 3.1 first)."""
import base64, difflib, io, json, os, re, subprocess, sys, urllib.request, uuid

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.dirname(HERE)), "long")]
SR = 24000
MAX_TTS = int(os.environ.get("MAX_TTS", "6"))
KEY = os.environ.get("GEMINI_KEY", "").strip()
API = "https://generativelanguage.googleapis.com/v1beta/models/"
calls = 0


def log(*a):
    print(*a, flush=True)


def gemini(model, body):
    req = urllib.request.Request(f"{API}{model}:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    return json.loads(urllib.request.urlopen(req, timeout=180).read())["candidates"][0]["content"]["parts"]


# ---------------- pictures ----------------
def cf_picture(prompt, seed, ref=None):
    """FLUX.2 klein; ref = an earlier picture of the same character, so it keeps the same look."""
    b = uuid.uuid4().hex
    body = b""
    for k, v in {"prompt": prompt[:2000], "width": "768", "height": "1344", "seed": str(seed)}.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    if ref:
        im = Image.open(ref).convert("RGB")
        im.thumbnail((500, 500))
        o = io.BytesIO()
        im.save(o, "JPEG", quality=92)
        body += (f'--{b}\r\nContent-Disposition: form-data; name="input_image_0"; filename="r.jpg"\r\n'
                 "Content-Type: image/jpeg\r\n\r\n").encode() + o.getvalue() + b"\r\n"
    body += f"--{b}--\r\n".encode()
    url = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID'].strip()}/ai/run/@cf/black-forest-labs/flux-2-klein-4b"
    req = urllib.request.Request(url, data=body, headers={"Authorization": "Bearer " + os.environ["CF_TOKEN"].strip(),
                                                          "Content-Type": f"multipart/form-data; boundary={b}"})
    return Image.open(io.BytesIO(base64.b64decode(json.loads(urllib.request.urlopen(req, timeout=180).read())["result"]["image"]))).convert("RGB")


def hf_picture(prompt, seed):
    from gradio_client import Client
    o = Client("black-forest-labs/FLUX.1-schnell", token=os.environ.get("HF_TOKEN", "").strip() or None).predict(
        prompt=prompt[:1500], seed=seed, randomize_seed=False, width=768, height=1344, num_inference_steps=4, api_name="/infer")
    return Image.open(o[0] if isinstance(o, (list, tuple)) else o).convert("RGB")


def agnes_picture(prompt, ref=None):
    """Agnes AI (free, secret AGNES_KEY); ref keeps a character's look."""
    key = os.environ.get("AGNES_KEY", "").strip()
    if not key:
        raise RuntimeError("no AGNES_KEY")
    body = {"model": "agnes-image-2.5-flash", "prompt": prompt, "size": "1K", "ratio": "9:16"}
    if ref:
        uri = "data:image/jpeg;base64," + base64.b64encode(open(ref, "rb").read()).decode()
        body["extra_body"] = {"image": [uri], "response_format": "b64_json"}
    else:
        body["return_base64"] = True
    req = urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"})
    x = json.loads(urllib.request.urlopen(req, timeout=240).read())["data"][0]
    raw = base64.b64decode(x["b64_json"].split(",")[-1]) if x.get("b64_json") else urllib.request.urlopen(x["url"], timeout=120).read()
    return Image.open(io.BytesIO(raw)).convert("RGB")


def pictures(st, d):
    ok, dead = True, set()
    for name, (prompt, ref) in st["pics"].items():
        p = os.path.join(d, name + ".jpg")
        if os.path.exists(p):
            continue
        for k, v in st["cast"].items():
            prompt = prompt.replace("{" + k + "}", v)
        prompt += ", " + st["look"]
        plain = prompt
        r = os.path.join(d, ref + ".jpg") if ref else None
        if r and os.path.exists(r):
            prompt = "Keep the same character design, clothes and art style as the reference image, in a new pose and new camera angle: " + prompt
        im = None
        for seed in (st.get("seeds", {}).get(name, 11), 77):
            for who, fn in (("agnes", lambda: agnes_picture(prompt, r if r and os.path.exists(r) else None)),
                            ("cf", lambda: cf_picture(prompt, seed, r if r and os.path.exists(r) else None)),
                            ("hf", lambda: hf_picture(plain, seed))):
                if who in dead:
                    continue
                try:
                    im = fn()
                    log("picture", name, who)
                    break
                except Exception as e:  # noqa: BLE001
                    log("picture", name, who, "failed", str(e)[:150], getattr(e, "read", lambda: b"")()[:200])
                    if "429" in str(e) and who == "cf" or "ZeroGPU" in str(e):   # daily free limit is used up
                        dead.add(who)
            if im:
                break
        if im:
            im.resize((768, 1344)).save(p, quality=91)
        else:
            ok = False
    return ok


# ---------------- voice ----------------
def tts(voice, style, text):
    global calls
    for model in ("gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview"):
        if calls >= MAX_TTS:
            raise SystemExit("voice call cap reached")
        calls += 1
        try:
            parts = gemini(model, {"contents": [{"parts": [{"text": style + "\n\n" + text}]}], "generationConfig": {
                "responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}})
            v = np.frombuffer(base64.b64decode(parts[0]["inlineData"]["data"]), np.int16).astype(np.float32) / 32768
            log("voice", voice, model, f"{len(v) / SR:.1f}s")
            return v
        except Exception as e:  # noqa: BLE001
            log("voice", voice, model, "failed", str(e)[:150])
    return None


def squeeze(v, keep=1.2):
    """Gemini sometimes adds minutes of silence: cut every silence down to `keep` seconds."""
    hop = SR // 50
    out, run = [], 0
    for i in range(0, len(v), hop):
        x = v[i:i + hop]
        run = run + 1 if np.sqrt(np.mean(x ** 2)) < 0.006 else 0
        if run <= keep * 50:
            out.append(x)
    return np.concatenate(out)


def split(v, texts):
    """Cut one take into its lines at the pauses: long pauses near the expected place win."""
    hop = SR // 50
    rms = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v) - hop, hop)])
    q = rms < max(0.006, np.percentile(rms, 90) * 0.06)
    ps, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]:
            j += 1
        if j - i >= 8 and i > 10 and j < len(q) - 10:
            ps.append(((i + j) / 2 * hop, (j - i) / 50))
        i = max(j, i + 1)
    exp = np.cumsum([len(t) for t in texts])[:-1] / sum(len(t) for t in texts) * len(v)
    if len(ps) < len(exp):
        return None
    import itertools
    best = min(itertools.combinations(ps, len(exp)),
               key=lambda c: sum(abs(p - e) / SR * 0.5 - min(w, 2.5) for (p, w), e in zip(c, exp)))
    edges = [0] + [int(p) for p, _ in best] + [len(v)]
    out = []
    for a, b in zip(edges, edges[1:]):
        x = v[a:b]
        nz = np.where(np.abs(x) > 0.012)[0]
        if not len(nz):
            return None
        out.append(x[max(0, nz[0] - 1000): nz[-1] + 2400])
    return out


def norm(s):
    s = re.sub(r"[\u064b-\u0652\u0670]", "", s)
    return re.sub(r"[^\u0600-\u06ff]|[،۔؟]", "", s.replace("ي", "ی").replace("ك", "ک"))


def heard(path):
    data = base64.b64encode(open(path, "rb").read()).decode()
    for model in ("gemini-flash-lite-latest", "gemini-flash-latest"):
        try:
            return "".join(x.get("text", "") for x in gemini(model, {"contents": [{"parts": [
                {"text": "Write down exactly what is said in this Urdu audio, in Urdu script. Only the words, nothing else."},
                {"inline_data": {"mime_type": "audio/mp3", "data": data}}]}], "generationConfig": {"temperature": 0}})).strip()
        except Exception as e:  # noqa: BLE001
            log("  listen", model, "failed", str(e)[:100])
    return None


def voices(st, d):
    ok = True
    for who, vo in st["voices"].items():
        idx = [i for i, l in enumerate(st["lines"]) if l["who"] == who]
        files = {i: os.path.join(d, f"v{i:02d}.mp3") for i in idx}
        if all(os.path.exists(f) for f in files.values()):
            continue
        texts = [st["lines"][i]["text"] for i in idx]
        style = vo["style"] + " Read ONLY the given lines, word for word, in Pakistani Urdu, with a one second pause between separate lines."
        v = tts(vo["name"], style, "\n\n".join(texts))
        if v is None:
            ok = False
            continue
        v = squeeze(v)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "128k",
                        os.path.join(d, f"take_{who}.mp3")], input=v.tobytes(), check=True)
        cl = split(v, texts)
        if not cl:
            log("voice", who, "could not be split")
            ok = False
            continue
        for i, x in zip(idx, cl):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "128k", files[i]],
                           input=x.tobytes(), check=True)
            h = heard(files[i])
            r = difflib.SequenceMatcher(None, norm(st["lines"][i]["text"]), norm(h or "")).ratio()
            log(f"line {i} {who} {len(x) / SR:.1f}s match {r:.2f} heard: {h}")
    return ok


if __name__ == "__main__":
    st = json.load(open(sys.argv[1], encoding="utf-8"))
    d = os.path.splitext(sys.argv[1])[0]
    os.makedirs(d, exist_ok=True)
    a = pictures(st, d)
    b = voices(st, d)
    log("pictures ok", a, "voices ok", b, "voice calls", calls)
    if not (a and b):
        raise SystemExit("something is missing, run again")
