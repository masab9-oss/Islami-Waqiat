"""Pictures for a sabaq video, Agnes only (no Cloudflare or HF, so no other channel's daily allowance is used).
STORY=name pics.py [names to remake, comma separated]. Existing pictures are kept."""
import base64, io, json, os, re, sys, time, urllib.error, urllib.request
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); STORY = os.environ["STORY"]; D += "/" + STORY
st = json.load(open(D + "/story.json"))
again = {n.split("/")[-1] for n in (sys.argv[1] if len(sys.argv) > 1 else "").split(",") if n and ("/" not in n or n.startswith(STORY + "/"))}   # "p02_1" or "sona/p02_1"
os.makedirs(D + "/pics", exist_ok=True)
KEY = os.environ["AGNES_KEY"].strip()
def agnes(prompt, refs, ratio="1:1"):
    body = {"model": "agnes-image-2.5-flash", "prompt": prompt, "size": "1K", "ratio": ratio}
    if refs:
        body["prompt"] = "Keep the same characters (same face, hair, clothes, colours) and the same art style as in the reference images, but draw a completely new scene and camera angle: " + prompt
        body["extra_body"] = {"image": ["data:image/jpeg;base64," + base64.b64encode(open(r, "rb").read()).decode() for r in refs], "response_format": "b64_json"}
    else:
        body["return_base64"] = True
    req = urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"})
    for n in range(4):
        try:
            d = json.loads(urllib.request.urlopen(req, timeout=200).read())["data"][0]
            raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=120).read()
            return Image.open(io.BytesIO(raw)).convert("RGB")
        except urllib.error.HTTPError as e:
            print("  ", e.code, e.read()[:200], flush=True)
            time.sleep(65 if e.code == 429 else 10)
        except Exception as e:  # noqa: BLE001
            print("  ", str(e)[:200], flush=True); time.sleep(10)
looks, bad, first = {}, 0, None
for i, s in enumerate(st["shots"]):
    for j, p in enumerate(s["prompts"]):
        name = f"p{i:02d}_{j}"; path = f"{D}/pics/{name}.jpg"
        who = [k for k in st["cast"] if "{" + k + "}" in p]
        if not os.path.exists(path) or name in again:
            refs = [looks[k] for k in who if k in looks]; t = p
            m = re.match(r"\[ref=([^\]]*)\] ?", p)              # "[ref=p02_1,sona/p20_0] ..." names the reference pictures; "[ref=]" = none
            if m: t = p[m.end():]; refs = [f"{D}/pics/{r}.jpg" if "/" not in r else f"{os.path.dirname(D)}/{r.replace('/', '/pics/')}.jpg" for r in filter(None, m[1].split(","))]
            look = st["look"] if who else st["look"].replace("people have simple friendly round faces with small dot eyes, objects and buildings are ordinary lifeless things without any eyes or faces, ", "realistic ordinary lifeless objects, no eyes, no faces, no smiles on anything, ")
            for k, v in st["cast"].items(): t = t.replace("{" + k + "}", v)
            im = agnes(t + ". " + look, list(dict.fromkeys(refs))[:3])
            if im is None:
                bad += 1; print("FAILED", name, flush=True); continue
            im.resize((1080, 1080), Image.LANCZOS).save(path, quality=92); print("made", name, im.size, flush=True); time.sleep(4)
        if len(who) == 1: looks.setdefault(who[0], path)   # a picture of two people as reference puts both into every next one
print("RESULT failed:", bad)
