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


os.makedirs("out", exist_ok=True)


def save(i, f):
    g = call("generate/status/" + i)[1]["generations"][0]
    open("out/" + f, "wb").write(urllib.request.urlopen(g["img"], timeout=60).read())
    print("SAVED", f, g.get("model"), g.get("worker_name"), g.get("gen_metadata"), flush=True)


try:
    save("8cf2238e-c0c0-464c-853d-1bd227dc9628", "first_z_15.webp")
except Exception as e:  # noqa: BLE001
    print("FIRST", e)
# grown-up scenes and scenes without people, small free-tier size, models that had shorter queues
TRY = [("Flux.1-Schnell fp8 (Compact)", 4, 1, "k_euler"), ("AlbedoBase XL (SDXL)", 24, 6, "k_euler_a"), ("Krea2-Turbo_fp8", 8, 1, "k_euler"), ("Z-Image-Turbo", 9, 1, "k_euler")]
jobs = []
for m, s, c, sm in TRY:
    for n in (3, 5, 9, 15):
        time.sleep(1.5)
        code, r = call("generate/async", body(m, s, 512, 896, prompt(n), sampler=sm, cfg=c))
        print("ASK", m, n, code, r.get("kudos") if code == 202 else r, flush=True)
        if code == 202:
            jobs.append((time.time(), m, n, r["id"]))
end = time.time() + 660
while jobs and time.time() < end:
    time.sleep(12)
    for j in list(jobs):
        t, m, n, i = j
        time.sleep(1)
        code, r = call("generate/check/" + i)
        if code == 200 and r["done"]:
            save(i, f"{m.split()[0].split('.')[0]}_{n}.webp")
            print("DONE", m, n, f"{time.time() - t:.0f}s", flush=True)
            jobs.remove(j)
for t, m, n, i in jobs:
    time.sleep(1)
    print("NOT DONE", m, n, call("generate/check/" + i))
