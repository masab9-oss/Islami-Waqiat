"""Two brand pictures (profile, banner) for the dog reels page, made with Agnes."""
import base64, io, json, os, time, urllib.error, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DOGS = ("The same two dogs as in the reference image: a fluffy golden-tan dog with long folded ears, and a slim black dog with tall "
        "pointed ears, a white muzzle stripe, a white chest patch and a red heart tag. A completely new photo, NOT a barber shop: no cape, "
        "no clipper, no mirror, no furniture. Photorealistic studio photograph, real fur detail, real dog anatomy, soft bright light, "
        "plain flat bright sunny-yellow background. Exactly two dogs. No people, no hands, no text, no logo. ")
JOBS = {
    "profile": ("1:1", DOGS + "Tight funny close-up of the two heads side by side, cheek to cheek, filling the frame, both fully visible with "
                "their ears inside the picture. The golden dog on the left stares into the camera with huge round shocked eyes and its "
                "mouth open. The black dog on the right laughs hard, eyes squeezed shut, mouth wide open."),
    "banner": ("16:9", DOGS + "Very wide shot. The golden dog sits at the far left, seen from the chest up, whipped cream and a cherry on top "
               "of its head, huge round shocked eyes, looking into the camera. The black dog is at the far right, seen from the chest up, "
               "laughing hard with eyes shut and mouth wide open. Both heads are at mid height and small enough that there is plenty of "
               "empty yellow space above and below them. The whole middle of the picture is empty plain yellow background."),
}


def agnes(prompt, ratio, ref):
    body = {"model": "agnes-image-2.5-flash", "prompt": prompt, "size": "2K", "ratio": ratio, "extra_body": {
        "image": ["data:image/jpeg;base64," + base64.b64encode(open(ref, "rb").read()).decode()], "response_format": "b64_json"}}
    req = urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations", data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + os.environ["AGNES_KEY"].strip(), "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"})
    for wait in (65, 0):
        try:
            d = json.loads(urllib.request.urlopen(req, timeout=300).read())["data"][0]
            break
        except urllib.error.HTTPError as e:
            print(e.code, e.read()[:300])
            if e.code != 429 or not wait:
                raise
            time.sleep(wait)
    raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=120).read()
    return Image.open(io.BytesIO(raw)).convert("RGB")


os.makedirs(HERE + "/out", exist_ok=True)
for name, (ratio, prompt) in JOBS.items():
    if os.path.exists(f"{HERE}/out/{name}.jpg"):
        continue
    im = agnes(prompt, ratio, HERE + "/ref.jpg")
    print(name, im.size)
    im.save(f"{HERE}/out/{name}.jpg", quality=95)
    time.sleep(6)
