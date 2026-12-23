"""AI Horde trial: queue state, kudos price and a few real pictures (nothing is uploaded or saved in the repo)."""
import json, os, sys, time, urllib.request, urllib.error
API = "https://aihorde.net/api/v2/"
H = {"User-Agent": "story-pictures/1.0", "apikey": "0000000000", "Client-Agent": "story-pictures:1:none", "Content-Type": "application/json"}


def call(path, body=None):
    try:
        r = urllib.request.urlopen(urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers=H), timeout=60)
        return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")[:400]


print("HEARTBEAT", call("status/heartbeat"))
code, ms = call("status/models?type=image")
if code != 200:
    print("MODELS", code, ms)
    sys.exit("API refused")
for m in sorted(ms, key=lambda m: -m["count"])[:12] + [m for m in ms if any(s in m["name"].lower() for s in ("flux", "qwen", "z-image"))]:
    print("MODEL", m["name"], "workers", m["count"], "queued", m["queued"], "eta", m["eta"], "perf", m["performance"])
print("PERF", call("status/performance")[1])

st = json.load(open("kahani/ammi1.json", encoding="utf-8"))


PR = [p for x in st["shots"] for p in (x.get("prompts") or [x["prompt"]])]


def prompt(n):
    p = PR[n]
    for k, v in st["cast"].items():
        p = p.replace("{" + k + "}", v)
    return p + ", " + st["look"]


def body(model, steps, w, h, p, sampler="k_euler", cfg=1, dry=False):
    return {"prompt": p, "models": [model], "nsfw": False, "censor_nsfw": True, "r2": True, "dry_run": dry, "slow_workers": True,
            "params": {"width": w, "height": h, "steps": steps, "cfg_scale": cfg, "sampler_name": sampler, "n": 1, "karras": False}}


CFG = [("Z-Image-Turbo", 8, 1), ("Flux.1-Schnell fp8 (Compact)", 4, 1), ("Qwen-Image_fp8", 20, 3)]
for m, s, c in CFG:
    for w, h in ((576, 1024), (768, 1344)):
        print("PRICE", m, s, f"{w}x{h}", call("generate/async", body(m, s, w, h, prompt(0), cfg=c, dry=True)))
os.makedirs("out", exist_ok=True)
jobs = []
for m, s, c in CFG[:2]:
    for n in range(0, len(PR), max(1, len(PR) // 5)):
        for w, h in ((768, 1344), (576, 1024)):
            code, r = call("generate/async", body(m, s, w, h, prompt(n), cfg=c))
            print("ASK", m, n, f"{w}x{h}", code, r, flush=True)
            if code == 202:
                jobs.append((time.time(), m, n, w, r["id"]))
                break
            time.sleep(2)
end = time.time() + 1200
while jobs and time.time() < end:
    time.sleep(15)
    for j in list(jobs):
        t, m, n, w, i = j
        code, r = call("generate/check/" + i)
        if code != 200:
            print("CHECK", n, code, r)
            continue
        if r["faulted"] or not r["is_possible"]:
            print("BAD", m, n, r)
        if r["done"]:
            g = call("generate/status/" + i)[1]["generations"][0]
            f = f"out/{m.split()[0].split('.')[0]}_{n}.webp"
            open(f, "wb").write(urllib.request.urlopen(g["img"], timeout=60).read())
            print("DONE", m, n, w, f"{time.time() - t:.0f}s", g.get("censored"), g.get("gen_metadata"), flush=True)
            jobs.remove(j)
for t, m, n, w, i in jobs:
    print("NOT DONE", m, n, call("generate/check/" + i))
