"""OVHcloud AI Endpoints free SDXL without a key (their documented limit: 2 requests a minute). Trial of 5 Ammi scenes."""
import base64, io, json, os, time, urllib.request, urllib.error
from PIL import Image
st = json.load(open("ammi1.json", encoding="utf-8"))
PR = [p for x in st["shots"] for p in (x.get("prompts") or [x["prompt"]])]
os.makedirs("out", exist_ok=True)
for n in (0, 5, 8, 12, 15):
    p = PR[n]
    for k, v in st["cast"].items():
        p = p.replace("{" + k + "}", v)
    body = {"model": "stable-diffusion-xl-base-v10", "prompt": p + ", " + st["look"], "size": "1024x1792"}
    t = time.time()
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request("https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/images/generations",
            data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "User-Agent": "story-pictures/1.0"}), timeout=180).read())
        im = Image.open(io.BytesIO(base64.b64decode(r["data"][0]["b64_json"]))).convert("RGB")
        im.save(f"out/s{n:02d}.jpg", quality=90)
        print("OVH", n, im.size, f"{time.time() - t:.0f}s", flush=True)
    except urllib.error.HTTPError as e:
        print("OVH", n, e.code, e.read()[:300], flush=True)
        if e.code in (401, 403, 404, 410, 422):
            break
    time.sleep(32)
