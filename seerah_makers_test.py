"""Compare free picture makers on hard Ep16 beats. Main's code and pictures are read from ./m; nothing is saved in the repo or sent to anyone.
Each key goes only to its own service. The Hugging Face Spaces are called without any token."""
import base64, io, json, os, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, "m/long")
import gen_pics as g

REF = {"room": "m/library/clips/20261210_AQADqRJrG3jO2VB-.jpg", "walk": "m/library/clips/20261213_AQADhBJrG2LG-FB-.jpg"}
STYLE = (" Hand-drawn graphic novel illustration, fine black ink line art with dense cross-hatching on every surface, muted palette of sand, "
         "warm brown and faded teal, paper grain, 6th-century Arabia. Every person wears a dark or coloured cloak and a wrapped turban, "
         "faces fully wrapped in cloth. Plain picture without any writing.")
GLOW = "a brilliant soft white glare of holy light pours in through {} and spills low over the ground, its misty edges dissolving into the air"
BEATS = {
    8: "Wide view, night, a narrow rocky valley under stars. " + GLOW.format("the gap between the cliffs") + ". Beside the glare walks one older man in a fine dark cloak, seen from behind.",
    14: "Wide view, night, a dark rocky valley. " + GLOW.format("a cleft in the rocks ahead") + ". A circle of seated men in cloaks lean toward the glare, seen from behind, warmly lit by it.",
    24: "Wide view at the edge of old Mecca, daytime. A man leads a camel by its rope, a fully covered woman holding a small child rides the camel, angry men in cloaks block the road, seen from behind.",
    32: "Wide view, a palm grove at dawn. " + GLOW.format("the opening between the palm trunks") + ". A tired traveller in a dusty brown cloak stands before the glare, seen from behind.",
}
KEEP = " Use the reference pictures only for the drawing style and the look of the light; draw a completely new scene."


def jpg(im):
    b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=93); return b.getvalue()


def agnes(p, refs=()):
    body = {"model": "agnes-image-2.5-flash", "prompt": p, "size": "1K", "ratio": "16:9"}
    if refs:
        body["extra_body"] = {"image": ["data:image/jpeg;base64," + base64.b64encode(open(REF[r], "rb").read()).decode() for r in refs],
                              "response_format": "b64_json"}
    else:
        body["return_base64"] = True
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + g.AGNES, "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"}), timeout=300).read())["data"][0]
    raw = base64.b64decode(r["b64_json"].split(",")[-1]) if r.get("b64_json") else urllib.request.urlopen(r["url"], timeout=120).read()
    return jpg(Image.open(io.BytesIO(raw)))


def klein(p, refs=()):
    b = "x" + str(time.time_ns()); body = b""
    for k, v in {"prompt": p, "width": "1280", "height": "720"}.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for i, r in enumerate(refs):
        im = Image.open(REF[r]).convert("RGB"); im.thumbnail((510, 510))
        body += (f'--{b}\r\nContent-Disposition: form-data; name="input_image_{i}"; filename="r{i}.jpg"\r\n'
                 "Content-Type: image/jpeg\r\n\r\n").encode() + jpg(im) + b"\r\n"
    body += f"--{b}--\r\n".encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(g.CF + "@cf/black-forest-labs/flux-2-klein-4b", data=body,
        headers={"Authorization": f"Bearer {g.T}", "Content-Type": f"multipart/form-data; boundary={b}"}), timeout=180).read())
    return jpg(Image.open(io.BytesIO(base64.b64decode(r["result"]["image"]))))


def space(name, api, **kw):
    from gradio_client import Client
    o = Client(name, token=False, verbose=False).predict(api_name=api, **kw)
    while isinstance(o, (list, tuple)):
        o = o[0]
    if isinstance(o, dict):
        o = o.get("path") or o.get("image", {}).get("path")
    return jpg(Image.open(o))


MAKERS = {
    "agnes": lambda p: agnes(p + STYLE),
    "agnesref": lambda p: agnes(p + STYLE + KEEP, ("room", "walk")),
    "klein4": lambda p: klein(p + STYLE),
    "klein4ref": lambda p: klein(p + STYLE + KEEP, ("room", "walk")),
    "zimage": lambda p: space("mrfakename/Z-Image-Turbo", "/generate_image", prompt=p + STYLE, height=720, width=1280,
                              num_inference_steps=9, seed=7, randomize_seed=False),
    "qwen": lambda p: space("Qwen/Qwen-Image-2512", "/infer", prompt=p + STYLE),
}


def run(name):
    out = {}
    for n, p in BEATS.items():
        for _ in range(2):
            t = time.time()
            try:
                out[n] = MAKERS[name](p)
                print("MADE", name, n, f"{time.time() - t:.0f}s", Image.open(io.BytesIO(out[n])).size, flush=True)
                break
            except Exception as e:  # noqa: BLE001
                msg = e.read()[:250] if isinstance(e, urllib.error.HTTPError) else str(e)[:250]
                print("ERR", name, n, type(e).__name__, msg, flush=True)
                time.sleep(25)
        else:
            break      # two failures in a row: this maker is out (limit or wrong call)
        time.sleep(4)
    return name, out


os.makedirs("out", exist_ok=True)
SETS = (["agnesref", "agnes"], ["klein4ref", "klein4"], ["zimage"], ["qwen"])      # one service's sets run one after the other
with ThreadPoolExecutor(4) as ex:
    jobs = [ex.submit(lambda ns: [run(n) for n in ns], ns) for ns in SETS]
    done = dict(r for j in jobs for r in j.result())
W, H = 640, 360
sheet = Image.new("RGB", (W * len(BEATS), H * len(done)))
for y, (name, out) in enumerate(done.items()):
    for x, n in enumerate(BEATS):
        if n not in out:
            continue
        open(f"out/{name}_{n}.jpg", "wb").write(out[n])
        sheet.paste(Image.open(io.BytesIO(out[n])).resize((W, H)), (x * W, y * H))
        print("CHECK", name, n, json.dumps(g.ask_eye(g.EYE_A, out[n], g.ADAB_Q)), flush=True)
sheet.save("out/sheet.jpg", quality=88)
print("ROWS", list(done), "COLS", list(BEATS))
