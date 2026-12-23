"""Agnes AI free pictures: 5 Ammi scenes. Ali's first picture is the reference for his later ones, so he keeps one look."""
import base64, io, json, os, sys, time, urllib.request, urllib.error
from PIL import Image
KEY = os.environ.get("AGNES_KEY", "").strip()
if not KEY:
    sys.exit("AGNES_KEY secret is missing")
st = json.load(open("ammi1.json", encoding="utf-8"))
PR = [p for x in st["shots"] for p in (x.get("prompts") or [x["prompt"]])]
os.makedirs("out", exist_ok=True)


def make(prompt, ref=None):
    body = {"model": "agnes-image-2.5-flash", "prompt": prompt, "size": "1K", "ratio": "9:16"}
    if ref:
        uri = "data:image/jpeg;base64," + base64.b64encode(open(ref, "rb").read()).decode()
        body["extra_body"] = {"image": [uri], "response_format": "b64_json"}
    else:
        body["return_base64"] = True
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"}), timeout=360).read())
    d = r["data"][0]
    raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=120).read()
    return Image.open(io.BytesIO(raw)).convert("RGB")


made = 0
for n, ref in ((0, None), (5, None), (8, "out/s00.jpg"), (14, "out/s00.jpg"), (15, None)):
    p = PR[n]
    for k, v in st["cast"].items():
        p = p.replace("{" + k + "}", v)
    p += ", " + st["look"]
    if ref and os.path.exists(ref):
        p = "Keep the same boy (same face, hair and clothes) and art style as the reference image, in a new scene: " + p
    else:
        ref = None
    t = time.time()
    for _ in range(3):
        try:
            im = make(p, ref)
            im.save(f"out/s{n:02d}.jpg", quality=92)
            made += 1
            print("AGNES", n, im.size, f"{time.time() - t:.0f}s", flush=True)
            break
        except urllib.error.HTTPError as e:
            print("AGNES", n, e.code, e.read()[:300], flush=True)
            if e.code in (400, 401, 403, 404):
                break
            time.sleep(60)
    time.sleep(8)
sys.exit(0 if made else 1)
