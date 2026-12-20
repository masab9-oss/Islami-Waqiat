"""Masab 20 Dec: koi bhi Reel/video FB ya IG par DO BAAR na jaye (17 Dec "Isai Rahib" FB par 2 baar gaya).
Post se theek pehle LIVE check: page/account par pehle se (scheduled bhi) jo hai us ke title/caption ki pehli line
se milaan. Same (ya 92%+ milta) = post NAHI, Telegram note. Live check na ho sake to local list (long/reels_ledger.json)
se check; dono ke baghair bhi file ka md5 milaan hota hai."""
import difflib, hashlib, json, os, re
import subprocess
import requests
import yt_upload as Y

PAGE = "1560061957181011"
LEDGER = "long/reels_ledger.json"
G = "https://graph.facebook.com/v19.0/"


def norm(t):
    t = (t or "").split("\n")[0]
    t = re.sub(r"https?://\S+|#\S+", " ", t.lower())
    t = re.sub(r"[^\w\u0600-\u06FF]+", " ", t)
    return " ".join(t.split())


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _proxy(toolkit, url):
    out = Y.tool("COMPOSIO_PROXY_EXECUTE", {"toolkit_slug": toolkit, "endpoint": url, "method": "GET"})
    d = out.get("data") if isinstance(out, dict) else None
    d = d.get("data", d) if isinstance(d, dict) else d
    return d


def _fb_live():
    acc = _proxy("facebook", G + "me/accounts?fields=id,access_token")
    acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
    tok = next(a["access_token"] for a in acc if a["id"] == PAGE)
    seen = []
    for edge in ("video_reels?fields=description,title", "videos?fields=description,title",
                 "posts?fields=message", "scheduled_posts?fields=message"):
        r = requests.get(G + PAGE + "/" + edge, params={"limit": 100, "access_token": tok}, timeout=60).json()
        for x in r.get("data", []):
            seen += [x.get("title"), x.get("description"), x.get("message")]
    return [s for s in seen if s]


def _ig_live():
    d = _proxy("instagram", "https://graph.instagram.com/v21.0/me/media?fields=caption&limit=100")
    d = d if isinstance(d, list) else (d or {}).get("data", [])
    return [x.get("caption") for x in d if x.get("caption")]


def duplicate(platform, title, caption, path=None):
    """'' = theek hai, warna wajah. platform: fb | ig"""
    keys = {norm(title), norm(caption)} - {""}
    led = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    md5 = _md5(path) if path and os.path.exists(path) else ""
    for e in led.get(platform, []):
        if md5 and e.get("md5") == md5:
            return f"yehi file pehle {platform} par ja chuki ({e.get('k', '')[:50]})"
        if e.get("k") in keys:
            return f"yehi title pehle {platform} par ja chuka: {e['k'][:60]}"
    try:
        live = _fb_live() if platform == "fb" else _ig_live()
    except Exception as ex:  # noqa: BLE001
        print(f"dup_guard: {platform} live check na ho saka ({ex}); local list se check hua")
        live = []
    for s in live:
        n = norm(s)
        for k in keys:
            # numbers must match exactly ("qist 12" vs "qist 2" are different videos), rest may differ a little
            if n and (n == k or (len(k) > 15 and re.findall(r"\d+", n) == re.findall(r"\d+", k)
                                 and difflib.SequenceMatcher(None, n, k).ratio() >= 0.92)):
                return f"{platform} par pehle se maujood: {s.splitlines()[0][:60]}"
    return ""


def record(platform, title, caption, path=None):
    md5 = _md5(path) if path and os.path.exists(path) else ""
    subprocess.run(["git", "pull", "-q", "--rebase"], capture_output=True)
    led = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    led.setdefault(platform, []).append({"k": norm(title) or norm(caption), "md5": md5})
    led[platform] = led[platform][-300:]
    json.dump(led, open(LEDGER, "w"), ensure_ascii=False, indent=0)
    for c in (["git", "add", LEDGER], ["git", "-c", "user.name=bot", "-c", "user.email=bot@users.noreply.github.com",
              "commit", "-qm", "reels ledger"], ["git", "pull", "-q", "--rebase"], ["git", "push", "-q"]):
        subprocess.run(c, capture_output=True)
