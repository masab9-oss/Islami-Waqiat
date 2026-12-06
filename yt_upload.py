"""Upload a video to YouTube from GitHub Actions, no Claude needed.

How: Composio (which already has YouTube permission for our channels) only STARTS the upload
(one small API call through its proxy, picking the right channel by its id). The video bytes
then go straight from GitHub to YouTube's upload address in pieces, so big Seerah episodes
work too. Video AND audio language are set to Urdu (ur) in that first call; we never edit
the metadata afterwards.

Needs secret COMPOSIO_API_KEY.

python yt_upload.py --channel islami|hairat --video out/video.mp4 --meta out/meta.json
       [--short] [--playlist PLxxxx] [--privacy public]
Prints the new video id on the last line, and writes it to $GITHUB_OUTPUT as video_id.
"""
import argparse, json, os, sys, time
import requests

CHANNELS = {"islami": "UCvNQEsBcww9tXC_z4ypXRrg", "hairat": "UCGVJPhwxU-UnWlUMui3mXVQ"}
API = "https://backend.composio.dev/api/v3"
YT = "https://www.googleapis.com"
CHUNK = 16 * 1024 * 1024


KEY = os.environ.get("COMPOSIO_API_KEY", "").strip()
HDR = ["x-api-key"]


def composio(method, path, **kw):
    r = requests.request(method, API + path, headers={HDR[0]: KEY}, timeout=120, **kw)
    if r.status_code == 401 and HDR[0] == "x-api-key":  # user/consumer keys use another header
        HDR[0] = "x-user-api-key"
        r = requests.request(method, API + path, headers={HDR[0]: KEY}, timeout=120, **kw)
    if r.status_code >= 400:
        raise SystemExit(f"Composio {path} -> {r.status_code}: {r.text[:500]}")
    return r.json()


def proxy(account, method, endpoint, body=None, params=()):
    data = {"connected_account_id": account, "endpoint": YT + endpoint, "method": method,
            "parameters": [{"name": n, "value": v, "type": t} for n, v, t in params]}
    if body is not None:
        data["body"] = body
    return composio("POST", "/tools/execute/proxy", json=data)


def find_account(channel_id):
    accounts, cursor = [], None
    while True:
        q = {"toolkit_slugs": "youtube", "statuses": "ACTIVE", "limit": 50}
        if cursor:
            q["cursor"] = cursor
        page = composio("GET", "/connected_accounts", params=q)
        accounts += [a["id"] for a in page.get("items", [])]
        cursor = page.get("next_cursor")
        if not cursor:
            break
    for acc in accounts:
        res = proxy(acc, "GET", "/youtube/v3/channels", params=[("part", "id", "query"), ("mine", "true", "query")])
        ids = [c.get("id") for c in ((res.get("data") or {}).get("items") or [])]
        if channel_id in ids:
            return acc
    raise SystemExit(f"Composio mein channel {channel_id} ka YouTube connection nahi mila ({len(accounts)} accounts dekhe)")


def put_file(url, path):
    size = os.path.getsize(path)
    start, tries = 0, 0
    with open(path, "rb") as f:
        while True:
            f.seek(start)
            chunk = f.read(CHUNK)
            end = start + len(chunk) - 1
            try:
                r = requests.put(url, data=chunk, timeout=600, headers={
                    "Content-Length": str(len(chunk)), "Content-Type": "video/mp4",
                    "Content-Range": f"bytes {start}-{end}/{size}"})
            except requests.RequestException as e:
                r = None
                print("upload piece failed:", e)
            if r is not None and r.status_code in (200, 201):
                return r.json()
            if r is not None and r.status_code == 308:
                rng = r.headers.get("Range")
                start = int(rng.split("-")[1]) + 1 if rng else 0
                tries = 0
                print(f"uploaded {start}/{size} bytes")
                continue
            if r is not None and r.status_code < 500 and r.status_code not in (408, 429):
                raise SystemExit(f"YouTube upload error {r.status_code}: {r.text[:500]}")
            tries += 1
            if tries > 8:
                raise SystemExit("YouTube upload: too many retries")
            time.sleep(min(60, 2 ** tries))
            # ask YouTube how much it already has
            q = requests.put(url, timeout=60, headers={"Content-Length": "0", "Content-Range": f"bytes */{size}"})
            if q.status_code in (200, 201):
                return q.json()
            rng = q.headers.get("Range")
            start = int(rng.split("-")[1]) + 1 if (q.status_code == 308 and rng) else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", choices=CHANNELS)
    ap.add_argument("--video")
    ap.add_argument("--meta")
    ap.add_argument("--check", action="store_true", help="only check the key reaches both channels")
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--playlist", default="")
    ap.add_argument("--privacy", default="public")
    a = ap.parse_args()
    if a.check:
        for name, cid in CHANNELS.items():
            print(name, "OK, account", find_account(cid))
        return

    meta = json.load(open(a.meta, encoding="utf-8"))
    title = (meta.get("yt_title") or meta["title"]).strip()
    if a.short and "#shorts" not in title.lower():
        title = title[:100 - 8].rstrip() + " #shorts"
    title = title[:100]
    desc = (meta.get("yt_description") or meta.get("description") or "")[:4900]
    tags = meta.get("yt_tags") or meta.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    total, keep = 0, []
    for t in tags:  # YouTube limit ~500 chars for all tags
        total += len(t) + 3
        if total > 480:
            break
        keep.append(t)

    acc = find_account(CHANNELS[a.channel])
    size = os.path.getsize(a.video)
    body = {"snippet": {"title": title, "description": desc, "tags": keep, "categoryId": "27",
                        "defaultLanguage": "ur", "defaultAudioLanguage": "ur"},
            "status": {"privacyStatus": a.privacy, "selfDeclaredMadeForKids": False}}
    res = proxy(acc, "POST", "/upload/youtube/v3/videos", body=body, params=[
        ("uploadType", "resumable", "query"), ("part", "snippet,status", "query"),
        ("X-Upload-Content-Type", "video/mp4", "header"), ("X-Upload-Content-Length", str(size), "header")])
    url = (res.get("headers") or {}).get("location") or (res.get("headers") or {}).get("Location")
    if not url:
        raise SystemExit(f"YouTube ne upload shuru nahi kiya: status {res.get('status')} {str(res.get('data'))[:500]}")
    print(f"uploading {a.video} ({size} bytes) as: {title}")
    video = put_file(url, a.video)
    vid = video["id"]
    sn = video.get("snippet", {})
    print("languages:", sn.get("defaultLanguage"), sn.get("defaultAudioLanguage"))

    if a.playlist:
        pr = proxy(acc, "POST", "/youtube/v3/playlistItems", params=[("part", "snippet", "query")],
                   body={"snippet": {"playlistId": a.playlist, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
        print("playlist:", pr.get("status"))

    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as fh:
            fh.write(f"video_id={vid}\n")
            fh.write(f"lang_ok={'yes' if sn.get('defaultAudioLanguage', '').startswith('ur') and sn.get('defaultLanguage', '').startswith('ur') else 'no'}\n")
    print(vid)


if __name__ == "__main__":
    main()
