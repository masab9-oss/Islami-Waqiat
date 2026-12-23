"""Make a story's missing pictures with Agnes AI (free) into kahani/pics/<story>/, where ai_story.py finds them as saved.
Usage: python kahani/agnes_pics.py kahani/ammi1.json [p00_0,p03_0]   (names = make these again)
story["refs"] = {"ali": "p00_0"}: that picture is made first and is the look reference for every other picture with {ali}."""
import base64
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ.get("AGNES_KEY", "").strip()


def make(prompt, refs):
    body = {"model": "agnes-image-2.5-flash", "prompt": prompt, "size": "1K", "ratio": "9:16"}
    if refs:
        body["extra_body"] = {"image": ["data:image/jpeg;base64," + base64.b64encode(open(r, "rb").read()).decode() for r in refs],
                              "response_format": "b64_json"}
    else:
        body["return_base64"] = True
    req = urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"})
    d = json.loads(urllib.request.urlopen(req, timeout=360).read())["data"][0]
    raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=120).read()
    return Image.open(io.BytesIO(raw)).convert("RGB")


def main():
    story = json.load(open(sys.argv[1], encoding="utf-8"))
    again = set(sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2] else set()
    out = os.path.join(HERE, "pics", os.path.splitext(os.path.basename(sys.argv[1]))[0])
    os.makedirs(out, exist_ok=True)
    jobs = []
    for i, sh in enumerate(story["shots"]):
        ps = sh.get("prompts") or [sh["prompt"]]
        jobs += [(f"p{i:02d}" if len(ps) == 1 else f"p{i:02d}_{j}", p) for j, p in enumerate(ps)]
    refs = story.get("refs", {})
    order = {n: k for k, n in enumerate(refs.values())}
    jobs.sort(key=lambda x: order.get(x[0], 99))
    failed = []
    for name, prompt in jobs:
        path = os.path.join(out, name + ".jpg")
        if os.path.exists(path) and name not in again:
            continue
        who = [k for k in re.findall(r"\{(\w+)\}", prompt) if refs.get(k) not in (None, name)]
        rp = [os.path.join(HERE, "pics", refs[k] + ".jpg") if "/" in refs[k] else os.path.join(out, refs[k] + ".jpg")   # "ammi1/p00" = from part 1
              for k in dict.fromkeys(who)]
        rp = [r for r in rp if os.path.exists(r)]
        for k, v in story.get("cast", {}).items():
            prompt = prompt.replace("{" + k + "}", v)
        prompt += ", " + story["look"] + ", correct natural anatomy, correct hands"
        if rp:
            prompt = ("Keep the same people (same face, hair, clothes) and the same art style as in the reference image"
                      + ("s" if len(rp) > 1 else "") + ", but draw a completely new scene and camera angle: " + prompt)
        for _ in range(4):
            try:
                im = make(prompt, rp)
                im.save(path, quality=92)
                print("made", name, im.size, "refs", [os.path.basename(r) for r in rp], flush=True)
                break
            except urllib.error.HTTPError as e:
                print(name, e.code, e.read()[:300], flush=True)
                if e.code in (400, 401, 403, 404):
                    failed.append(name)
                    break
                time.sleep(60)
            except Exception as e:  # noqa: BLE001
                print(name, str(e)[:200], flush=True)
                time.sleep(20)
        else:
            failed.append(name)
        time.sleep(6)
    if failed:
        sys.exit("not made: " + ", ".join(failed))


if __name__ == "__main__":
    if not KEY:
        sys.exit("AGNES_KEY secret is missing")
    main()
