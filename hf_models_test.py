"""Small test of official Spaces for later use. No token is sent. Pictures are only measured; the one moving clip goes to Masab's Telegram as a sample."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from gradio_client import Client, handle_file
from PIL import Image
P = ("Wide view, a palm grove at dawn beside a stream, mud houses in the distance, no people. Hand-drawn graphic novel illustration, "
     "fine black ink line art with dense cross-hatching, muted sand, brown and teal, paper grain, no writing.")
PIC = "https://raw.githubusercontent.com/masab9-oss/Islami-Waqiat/66fa3b1/kahani/pics/ammi1/p06.jpg"
MOVE = ("The mother writes slowly in the notebook with her pencil, stops, blinks and looks softly at the page; the lamp light flickers gently; "
        "slow camera push in. Same face, clothes, colours and hand-painted anime style. Nobody talks.")
WANT = {"prompt": P, "resolution": "1280x720 ( 16:9 )", "width": 1280, "height": 720}


def files(o):
    if isinstance(o, dict):
        return files(o.get("path") or o.get("video") or o.get("image") or list(o.values()))
    if isinstance(o, (list, tuple)):
        return [f for x in o for f in files(x)]
    return [o] if isinstance(o, str) and os.path.exists(o) else []


def run(space, names, over):
    c = None
    try:
        c = Client(space, token=False, verbose=False)
        eps = c.view_api(return_format="dict", print_info=False)["named_endpoints"]
        ep = next((n for n in names if n in eps), None)
        print("API", space, {n: [p["parameter_name"] for p in v["parameters"]] for n, v in eps.items() if n in names} or list(eps), flush=True)
        if not ep:
            return None
        ps = {p["parameter_name"] for p in eps[ep]["parameters"]}
        kw = {k: v for k, v in over.items() if k in ps}
        t = time.time()
        f = files(c.predict(api_name=ep, **kw))
        print("MADE", space, f"{time.time() - t:.0f}s", [(os.path.basename(x), os.path.getsize(x), Image.open(x).size if x.endswith(("png", "webp", "jpg", "jpeg")) else "") for x in f], flush=True)
        return f
    except Exception as e:  # noqa: BLE001
        print("ERR", space, type(e).__name__, str(e)[:300], flush=True)


v = run("Lightricks/LTX-2-3", ["/generate_video", "/generate"], {"input_image": handle_file(PIC), "prompt": MOVE, "duration": 4.0, "enhance_prompt": False,
        "randomize_seed": False, "seed": 10, "width": 576, "height": 1024})
if v:
    os.makedirs("vid", exist_ok=True)
    open("vid/ltx.mp4", "wb").write(open(v[0], "rb").read())
run("Tongyi-MAI/Z-Image-Turbo", ["/generate"], WANT)
run("black-forest-labs/flux-3-image-klein", ["/infer", "/generate"], WANT)
