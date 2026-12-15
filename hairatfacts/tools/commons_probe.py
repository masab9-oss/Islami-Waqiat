"""Find public-domain archival photos on Wikimedia Commons for given searches; save 1280px copies + a credits list.
    python hairatfacts/tools/commons_probe.py OUTDIR "query 1" "query 2" ...
"""
import json, os, sys, urllib.parse, urllib.request

UA = {"User-Agent": "HairatFactsBot/1.0 (GitHub Actions; video research)"}
API = "https://commons.wikimedia.org/w/api.php?"


def get(params):
    return json.loads(urllib.request.urlopen(urllib.request.Request(API + urllib.parse.urlencode(params), headers=UA), timeout=60).read())


out = sys.argv[1]; os.makedirs(out, exist_ok=True); credits = []
for qi, q in enumerate(sys.argv[2:]):
    r = get({"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 6,
             "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1280, "format": "json"})
    pages = sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    n = 0
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        if not any(k in lic.lower() for k in ("public domain", "pd", "cc0")) or ii.get("width", 0) < 500:
            continue
        f = os.path.join(out, f"q{qi}_{n}.jpg")
        open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(ii["thumburl"], headers=UA), timeout=60).read())
        credits.append({"file": os.path.basename(f), "query": q, "title": p["title"], "license": lic, "url": ii.get("descriptionurl")})
        print(q, "->", p["title"], lic); n += 1
        if n == 3:
            break
json.dump(credits, open(os.path.join(out, "credits.json"), "w"), indent=1)
