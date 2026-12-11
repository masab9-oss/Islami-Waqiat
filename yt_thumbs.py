"""Seerah qiston par custom thumbnail lagao (sirf thumbnails.set; title/description/language ko haath nahi lagta).

Har qist jo long/youtube.json mein hai aur long/thumbs_done.json mein nahi:
thumbnail = long/thumbs/epNN.jpg (na ho to release 'seerah' ki epNN.mp4 / epNN_draft.mp4 se long/thumb.py banata hai).
Needs COMPOSIO_API_KEY, GH_TOKEN. Usage: python yt_thumbs.py [NN ...]
"""
import json, os, subprocess, sys
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yt_upload import proxy, proxy_channel, CHANNELS  # noqa: E402

YT = "long/youtube.json"
DONE = "long/thumbs_done.json"


def make_jpg(ep):
    jpg = f"long/thumbs/ep{ep}.jpg"
    if os.path.exists(jpg):
        return jpg
    os.makedirs("long/thumbs", exist_ok=True)
    for name in (f"ep{ep}.mp4", f"ep{ep}_draft.mp4"):
        if subprocess.run(["gh", "release", "download", "seerah", "-p", name, "-O", "thumb_src.mp4",
                           "--clobber"]).returncode == 0:
            subprocess.run([sys.executable, "long/thumb.py", ep, "thumb_src.mp4", jpg], check=True)
            os.remove("thumb_src.mp4")
            return jpg
    raise SystemExit(f"Ep{ep}: video release mein nahi, thumbnail nahi ban saka")


def set_thumb(vid, jpg):
    size = os.path.getsize(jpg)
    res = proxy("POST", "/upload/youtube/v3/thumbnails/set", params=[
        ("videoId", vid, "query"), ("uploadType", "resumable", "query"),
        ("X-Upload-Content-Type", "image/jpeg", "header"), ("X-Upload-Content-Length", str(size), "header")])
    h = res.get("headers") or {}
    url = h.get("location") or h.get("Location")
    if not url:
        body = str(res.get("data"))[:500]
        if "quota" in body.lower():
            raise SystemExit("QUOTA: " + body)
        raise SystemExit(f"thumbnail shuru nahi hua: {res.get('status')} {body}")
    r = requests.put(url, data=open(jpg, "rb").read(), timeout=120,
                     headers={"Content-Type": "image/jpeg", "Content-Length": str(size)})
    if r.status_code == 403 and "permissions" in r.text:
        raise SystemExit("VERIFY: channel verified nahi, custom thumbnail ki ijazat nahi (youtube.com/verify)")
    if r.status_code not in (200, 201):
        raise SystemExit(f"thumbnail upload error {r.status_code}: {r.text[:500]}")
    print(vid, "thumbnail set:", r.json().get("items", [{}])[0].get("maxres", {}).get("url", "ok"))


def main():
    chans = proxy_channel()
    if [c[0] for c in chans] != [CHANNELS["islami"]]:
        raise SystemExit(f"Composio ka YouTube abhi {chans} hai, Islami Waqiat nahi. Kuch nahi badla.")
    eps = json.load(open(YT))["episodes"]
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}
    want = sys.argv[1:] or sorted(e for e in eps if done.get(e) != eps[e])
    for ep in want:
        if "thumb_text" not in json.load(open(f"long/ep{ep}.json", encoding="utf-8")):
            print(f"Ep{ep}: thumb_text nahi, skip")
            continue
        set_thumb(eps[ep], make_jpg(ep))
        done[ep] = eps[ep]
        json.dump(done, open(DONE, "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
