import base64, io, json, os, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
STYLE = ("Modern hand-drawn anime film still: clean dark ink outlines, cel shading, detailed painterly background, warm golden late-afternoon sun, "
         "strong rim light, dappled shadows, old Lahore, Pakistan, cinematic composition, rich colours. Correct hands with five fingers. "
         "No text, no letters, no watermark.")
P = {1: ("Seen from behind and slightly to the side: an elderly grandmother wrapped in a full cream chadar with an embroidered red floral border that covers her head and body, her face hidden, "
         "placing an old brass pocket watch into the hands of a small boy in a sky-blue shalwar kameez who looks up at her. Courtyard of an old brick haveli, arched doorway with blue tiles, "
         "neem branches overhead, orange marigolds. ", "یہ گھڑی مجھے دادی نے جاتے ہوئے دی تھی۔"),
     2: ("Close medium shot of a young Pakistani man about 25, wavy black hair, light beard, dark green kurta with band collar, looking down with sad thoughtful eyes at an old open brass pocket watch in his palm. "
         "Behind him a small old watch repair shop, weathered blue wooden shelves full of brass clocks, bazaar street and a mosque dome in soft sunlight. ", "برسوں بعد، وہ گھڑی اچانک خود چل پڑی۔"),
     3: ("Over-the-shoulder view from behind of a young woman in a full mustard-yellow hijab and loose long-sleeved mustard dress with embroidered cuffs, her face hidden, lifting one folded, yellowed, blank paper letter "
         "out of a carved wooden chest that holds folded cloth. Dim old room, sunbeam through a lattice window, turquoise painted wooden wall. ", "اور صندوق سے دادی کا آخری خط نکلا۔")}
os.makedirs("out", exist_ok=True)

def make(i):
    body = {"model": "agnes-image-2.5-flash", "prompt": P[i][0] + STYLE, "size": "1K", "ratio": "1:1", "return_base64": True}
    req = urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + os.environ["AGNES_KEY"].strip(), "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"})
    for wait in (65, 65, 0):
        try:
            d = json.loads(urllib.request.urlopen(req, timeout=240).read())["data"][0]; break
        except urllib.error.HTTPError as e:
            if e.code != 429 or not wait: raise
            time.sleep(wait)
    raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=120).read()
    im = Image.open(io.BytesIO(raw)).convert("RGB"); print(i, im.size)
    im.save(f"out/plain{i}.png")
    im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    dr, s = ImageDraw.Draw(im), 46
    f = ImageFont.truetype("long/assets/fonts/NotoNastaliqUrdu-Bold.ttf", s)
    dr.text((540, im.height - 95), P[i][1], font=f, fill="white", anchor="mm", direction="rtl", language="ur", stroke_width=4, stroke_fill="black")
    im.save(f"out/final{i}.jpg", quality=94)

with ThreadPoolExecutor(3) as ex: list(ex.map(make, [int(x) for x in os.environ["ONLY"].split(",")]))
