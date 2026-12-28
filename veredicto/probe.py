"""Finds free photos (CC BY, CC BY-SA, CC0, public domain) on Wikimedia Commons: veredicto/probe/NAME.json + a numbered contact sheet."""
import io, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
UA = {"User-Agent": "DocumentaryPhotoFinder/1.0 (GitHub Actions)"}
D = os.path.dirname(os.path.abspath(__file__))


def get(url, **p):
    if p:
        url += "?" + urllib.parse.urlencode(p)
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25).read()
        except Exception as e:  # noqa: BLE001
            err = e; print(str(e)[:80], url[:110], flush=True); time.sleep(4 * (i + 1))
    raise err


def api(**p):
    for i in range(4):                                       # an answer without results can be a refusal: show it and ask again
        r = json.loads(get("https://commons.wikimedia.org/w/api.php", action="query", format="json", prop="imageinfo", iiprop="url|extmetadata|size|mime", iiurlwidth=1920, **p))
        if "error" not in r:
            break
        print("ANSWER", str(r["error"])[:160], flush=True); time.sleep(8 * (i + 1))
    time.sleep(1); return r.get("query", {}).get("pages", {}).values()


def find(name, wants, cap=48):
    seen, out = set(), []
    for w in wants:
        try:
            pages = api(generator="categorymembers", gcmtitle=w, gcmtype="file", gcmlimit=100) if w.startswith("Category:") else \
                api(generator="search", gsrsearch=w, gsrnamespace=6, gsrlimit=30)
        except Exception as e:  # noqa: BLE001
            print(name, w, "failed", e); continue
        n = 0; no = {}
        for p in pages:
            ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
            lic = m.get("LicenseShortName", {}).get("value", "")
            if p["title"] in seen or ii.get("mime") not in ("image/jpeg", "image/png") or ii.get("width", 0) < 1000 \
                    or not re.match(r"(cc.by(-sa)?[ -]\d|cc0|public domain|pd)", lic, re.I):
                k = lic if ii.get("width", 0) >= 1000 else "small"; no[k] = no.get(k, 0) + 1; continue
            seen.add(p["title"]); n += 1
            out.append({"title": p["title"][5:], "url": ii.get("thumburl") or ii["url"], "page": ii["descriptionurl"], "w": ii["width"], "h": ii["height"],
                        "lic": lic, "by": re.sub(r"<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip()[:80],
                        "desc": re.sub(r"<[^>]+>", "", m.get("ImageDescription", {}).get("value", "")).strip()[:160], "from": w})
        print(name, w, n, no, flush=True)
    out = out[:cap]; os.makedirs(D + "/probe", exist_ok=True)
    json.dump(out, open(f"{D}/probe/{name}.json", "w"), ensure_ascii=False, indent=0)

    def th(x):
        try:
            im = Image.open(io.BytesIO(get(x["url"].replace("/1920px-", "/250px-")))).convert("RGB"); im.thumbnail((300, 210)); return im
        except Exception:  # noqa: BLE001
            return Image.new("RGB", (300, 210), "red")
    with ThreadPoolExecutor(3) as ex:
        ims = list(ex.map(th, out))
    S = Image.new("RGB", (6 * 304, (len(ims) + 5) // 6 * 214)); d = ImageDraw.Draw(S); f = ImageFont.load_default(26)
    for i, im in enumerate(ims):
        x, y = i % 6 * 304, i // 6 * 214; S.paste(im, (x, y)); d.rectangle((x, y, x + 40, y + 28), fill="black"); d.text((x + 3, y), str(i), fill="yellow", font=f)
    S.save(f"{D}/probe/{name}.jpg", quality=80)


os.makedirs(D + "/probe", exist_ok=True)
for name, wants in json.load(open(D + "/probe_wants.json")).items():
    if name in sys.argv[1:]:
        find(name, wants)
