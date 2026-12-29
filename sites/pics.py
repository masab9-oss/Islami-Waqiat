"""Namune ke liye: pehle 9 mauzu/logon ki azad tasveerein chhoti kar ke sites/preview mein rakho."""
import io, json, os, time, urllib.request
from PIL import Image
from write import HERE, UA, picture
os.makedirs(HERE + "/preview", exist_ok=True)
out = {}
for site, names in (("facts", [t[1] for t in json.load(open(HERE + "/facts/topics.json"))][:9]), ("stars", json.load(open(HERE + "/stars/people.json"))[:9])):
    for n, x in enumerate(names):
        p = picture(x)
        if p:
            try:
                im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(p["url"], headers=UA)).read())).convert("RGB")
                im.thumbnail((1280, 1280)); im.save(f"{HERE}/preview/{site}{n}.jpg", quality=80); out[f"{site}{n}"] = p; print(site, n, x, p["licence"])
            except Exception as e:  # noqa: BLE001
                print(x, e)
        time.sleep(1)
json.dump(out, open(HERE + "/preview/pics.json", "w"), indent=1)
