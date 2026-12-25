"""Realistic channel artwork candidates (Agnes AI) -> brand/ai/KEY.jpg"""
import base64, io, json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(D + "/art.json"))


def one(k):
    ratio, prompt = A[k]  # one retry a minute apart when busy
    if os.path.exists(f"{D}/ai/{k}.jpg"):
        return
    r = urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", headers={"Authorization": "Bearer " + os.environ["AGNES_KEY"].strip(), "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"},
                               data=json.dumps({"model": "agnes-image-2.5-flash", "size": "2K", "ratio": ratio, "return_base64": True, "prompt": prompt}).encode())
    for i in range(4):
        try:
            d = json.loads(urllib.request.urlopen(r, timeout=200).read())["data"][0]
            raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=100).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB"); im.save(f"{D}/ai/{k}.jpg", quality=94); print(k, im.size, flush=True); return
        except Exception as e:  # noqa: BLE001
            print(k, str(e)[:120], flush=True); import time; time.sleep(45)


os.makedirs(D + "/ai", exist_ok=True)
with ThreadPoolExecutor(1) as ex:
    list(ex.map(one, A))
