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
import argparse, json, os, re, sys, time
import requests

CHANNELS = {"islami": "UCvNQEsBcww9tXC_z4ypXRrg", "hairat": "UCGVJPhwxU-UnWlUMui3mXVQ", "animal": "UC0fvTtwj2KAQI5dQEuZODMw", "space": "UCMyPZ_yEPXSec2jYXZwiokA", "kahani": "UCylZAl1hsPXepJABFsSmvQw", "adalat": "UCbD7aNQhMRZK4n4YdPfTmfw", "usdin": "UCKKsYoEn0usfhBUqLIfoK2w"}
# workbench channels: Composio account alias + YouTube category (15 = Pets & Animals)
WB_ACCOUNTS = {"hairat": ("hairat-facts", "27"), "animal": ("animal-facts", "15"), "space": ("cosmic-facts", "28"), "kahani": ("asal-kahani", "24"), "adalat": ("", "23"), "usdin": ("", "24")}
MCP = "https://connect.composio.dev/mcp"
YT = "https://www.googleapis.com"
CHUNK = 16 * 1024 * 1024
KEY = os.environ.get("COMPOSIO_API_KEY", "").strip()   # Composio "consumer" key (ck_...)
_sid = {}
_n = [0]


def _rpc(method, params=None, notify=False):
    h = {"x-consumer-api-key": KEY, "Content-Type": "application/json",
         "Accept": "application/json, text/event-stream"}
    if _sid.get("id"):
        h["Mcp-Session-Id"] = _sid["id"]
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        msg["params"] = params
    if not notify:
        _n[0] += 1
        msg["id"] = _n[0]
    r = requests.post(MCP, json=msg, headers=h, timeout=300)
    if r.headers.get("mcp-session-id"):
        _sid["id"] = r.headers["mcp-session-id"]
    if r.status_code >= 400:
        raise SystemExit(f"Composio MCP {method} -> {r.status_code}: {r.text[:400]}")
    if notify:
        return None
    txt = r.text
    if "text/event-stream" in r.headers.get("content-type", ""):
        msgs = []
        for ev in txt.replace("\r\n", "\n").split("\n\n"):
            data = "\n".join(l[5:].lstrip() if l.startswith("data: ") else l[5:]
                             for l in ev.split("\n") if l.startswith("data:"))
            if data.strip():
                msgs.append(json.loads(data))
        msgs = [m for m in msgs if m.get("id") == msg["id"]] or msgs
        res = msgs[-1]
    else:
        res = r.json()
    if "error" in res:
        raise SystemExit(f"Composio MCP {method} error: {str(res['error'])[:400]}")
    return res["result"]


FB_ACCOUNT = os.environ.get("FB_ACCOUNT", "islamic-waqiat-fb-3")   # Composio alias; change here after a new Facebook login


def tool(name, args):
    if not _sid.get("init"):
        _rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                            "clientInfo": {"name": "islami-waqiat-actions", "version": "1"}})
        _rpc("notifications/initialized", notify=True)
        _sid["init"] = True
    for t in args.get("tools") or []:      # two Facebook logins are connected (the older one is dead): Composio wants one named
        if name == "COMPOSIO_MULTI_EXECUTE_TOOL" and str(t.get("tool_slug", "")).startswith("FACEBOOK_"):
            t.setdefault("account", FB_ACCOUNT)
    res = _rpc("tools/call", {"name": name, "arguments": args})
    text = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
    try:
        out = json.loads(text)
    except ValueError:
        raise SystemExit(f"{name}: unexpected reply {text[:400]}")
    if res.get("isError"):
        raise SystemExit(f"{name} failed: {text[:400]}")
    return out


_tok = {}
CUR = ["islami"]   # proxy() kis channel ke apne token se chale
LANG = {"islami": ("ur", "27"), "hairat": ("ur", "27"), "animal": ("en", "15"), "space": ("en", "28"), "kahani": ("ur", "24"), "adalat": ("ur", "23"), "usdin": ("ur", "24")}


def google_token(ch=None):
    """Masab ka apna Google OAuth client (apna quota). Secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_<CHANNEL>."""
    ch = ch or CUR[0]
    t = _tok.get(ch)
    if t and t[1] > time.time() + 60:
        return t[0]
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
        "refresh_token": os.environ.get("YT_REFRESH_" + ch.upper(), "").strip(), "grant_type": "refresh_token"})
    if r.status_code != 200:
        raise SystemExit(f"apna Google token ({ch}) nahi mila: {r.status_code} {r.text[:300]}")
    j = r.json()
    _tok[ch] = (j["access_token"], time.time() + int(j.get("expires_in", 3600)))
    return j["access_token"]


def direct(ch=None):
    ch = ch or CUR[0]
    key = "ok_" + ch
    if key not in _tok:
        _tok[key] = all(os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_" + ch.upper()))
        if _tok[key]:
            try:
                google_token(ch)
            except Exception as e:  # noqa: BLE001  ghalat token: Composio par wapas, kaam na ruke
                print("::warning::" + str(e) + " -> Composio se chalega")
                _tok[key] = False
    return _tok[key]


def proxy(method, endpoint, body=None, params=()):
    if direct():   # Composio ke shared quota ke bajaye seedha YouTube API (Composio jaisa jawab)
        q = {n: v for n, v, t in params if t == "query"}
        h = {n: v for n, v, t in params if t == "header"}
        h["Authorization"] = "Bearer " + google_token()
        r = requests.request(method, YT + endpoint, params=q, headers=h, timeout=120,
                             json=body if body is not None else None)
        try:
            data = r.json()
        except ValueError:
            data = r.text
        return {"status": r.status_code, "headers": dict(r.headers), "data": data}
    a = {"toolkit_slug": "youtube", "endpoint": YT + endpoint, "method": method}
    if params:
        a["parameters"] = [{"name": n, "value": v, "type": t} for n, v, t in params]
    if body is not None:
        a["body"] = body
    out = tool("COMPOSIO_PROXY_EXECUTE", a)
    return out.get("data", out)


HAIRAT_CODE = r"""
import json, zipfile, io, requests
import os
RUN, ART, META, BRANCH, ACC, CAT, PRIV = %(run)s, %(art)r, %(meta)r, %(branch)r, %(acc)r, %(cat)r, %(priv)r
os.makedirs('/home/user/hf_up', exist_ok=True)
if BRANCH:  # video ek temp branch par (artifact storage ki zaroorat nahi)
    c, e = proxy_execute('GET', f'https://api.github.com/repos/masab9-oss/Islami-Waqiat/contents/video.mp4?ref={BRANCH}', 'github')
    open('/home/user/hf_up/video.mp4', 'wb').write(requests.get(c['download_url'], timeout=150).content)
else:
    a, e = proxy_execute('GET', f'https://api.github.com/repos/masab9-oss/Islami-Waqiat/actions/runs/{RUN}/artifacts', 'github')
    aid = [x['id'] for x in a['artifacts'] if x['name'] == ART][0]
    r, e = run_composio_tool('GITHUB_DOWNLOAD_AN_ARTIFACT', {'owner': 'masab9-oss', 'repo': 'Islami-Waqiat', 'artifact_id': aid}, account='github_henry-rue')
    z = zipfile.ZipFile(io.BytesIO(requests.get(r['data']['artifact_file']['s3url'], timeout=150).content))
    z.extract('video.mp4', '/home/user/hf_up')
u, e = upload_local_file('/home/user/hf_up/video.mp4')
args = dict(META, categoryId=CAT, privacyStatus=PRIV,
            videoFile={'name': 'video.mp4', 'mimetype': 'video/mp4', 's3key': u['s3key']})
y, e = None, 'skip'
if CAT in ('15', '28'):  # English channels: ask for English video+audio language (tool may not support it -> retry plain)
    y, e = run_composio_tool('YOUTUBE_MULTIPART_UPLOAD_VIDEO', dict(args, defaultLanguage='en', defaultAudioLanguage='en'), account=ACC)
if e:
    y, e = run_composio_tool('YOUTUBE_MULTIPART_UPLOAD_VIDEO', args, account=ACC)
d = (y or {}).get('data', y) or {}
vid = d.get('id') or (d.get('response_data') or {}).get('id') or (d.get('video') or {}).get('id')
lang = ''
if vid and CAT in ('15', '28'):
    try:
        dd, ee = run_composio_tool('YOUTUBE_GET_VIDEO_DETAILS_BATCH', {'id': [vid], 'parts': ['snippet']}, account=ACC)
        sn = ((dd or {}).get('data', dd) or {}).get('items', [{}])[0].get('snippet', {})
        lang = f"{sn.get('defaultLanguage')}/{sn.get('defaultAudioLanguage')}"
    except Exception as x:
        lang = 'check failed ' + str(x)[:80]
print('RESULT ' + json.dumps({'err': str(e)[:300] if e else '', 'id': vid, 'raw': str(y)[:400], 'lang': lang}))
"""


def upload_hairat(run_id, artifact, title, desc, tags, branch="", channel="hairat", privacy="public"):
    acc, cat = WB_ACCOUNTS[channel]
    sess = tool("COMPOSIO_SEARCH_TOOLS", {"queries": [{"use_case": "upload a video to youtube channel"}],
                                          "session": {"generate_id": True}})
    sid = (sess.get("data") or {}).get("session", {}).get("id") or (sess.get("session") or {}).get("id")
    code = HAIRAT_CODE % {"run": int(run_id or 0), "art": artifact, "branch": branch,
                          "meta": {"title": title, "description": desc, "tags": tags}, "acc": acc, "cat": cat, "priv": privacy}
    args = {"code_to_execute": code, "thought": f"Upload {channel} Short"}
    if sid:
        args["session_id"] = sid
    out = tool("COMPOSIO_REMOTE_WORKBENCH", args)
    stdout = str((out.get("data") or {}).get("stdout", "")) or json.dumps(out)
    line = [l for l in stdout.splitlines() if l.startswith("RESULT ")]
    if not line:
        raise SystemExit("Hairat upload: workbench ne jawab nahi diya: " + stdout[-800:])
    res = json.loads(line[-1][7:])
    if res.get("err"):
        raise SystemExit("Hairat upload error: " + res["err"])
    vid = res.get("id")
    if res.get("lang"):
        print("languages (video/audio):", res["lang"])
    if not vid:
        raise SystemExit("Hairat upload: video id nahi mili: " + res.get("raw", ""))
    return vid


def proxy_channel():
    d = proxy("GET", "/youtube/v3/channels", params=[("part", "id,snippet", "query"), ("mine", "true", "query")])
    items = (d.get("data") or {}).get("items") or []
    if not items:
        if "quotaExceeded" in json.dumps(d):
            raise SystemExit("QUOTA: YouTube ka aaj ka quota khatam (08:00 UTC par wapas aata hai)")
        print("::warning::proxy channels reply: " + json.dumps(d)[:700])
    return [(c["id"], c["snippet"]["title"]) for c in items]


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



HASH = re.compile(r"#[^\s#]+")


def seo_fix(title, desc, tags):
    """26 Dec (Masab): har video mein keywords lazmi. Har channel, har upload:
    - title ka asal jumla (| ya # se pehle, emoji ke baghair) description ki pehli line mein ho (search ke liye);
    - hashtags title + description mila kar 3 se zyada nahi (YouTube 3 se zyada hon to faida nahi, 15+ par sab nazar-andaz);
    - tags mein title ka asal jumla bhi ho."""
    clean = lambda x: re.sub(r"\s{2,}", " ", re.sub(r"[^\w\s'?!.,:\-\u0600-\u06FF\u0900-\u097F]", "", x)).strip(" -:")
    segs = [clean(x) for x in re.split(r"\|", re.split(r"#", title)[0]) if clean(x)]
    main = segs[0] if segs else ""
    line1 = " | ".join(segs[:2])                      # Urdu + Roman dono (search dono mein)
    th = HASH.findall(title)
    if len(th) > 2:                                   # title mein sirf #shorts aur ek aur
        for x in th[2:]:
            title = title.replace(" " + x, "").replace(x, "")
        th = th[:2]
    room = max(0, 3 - len(th))
    seen = {x.lower() for x in th}
    out = []
    for line in desc.split("\n"):
        for x in HASH.findall(line):
            if x.lower() in seen or room == 0:
                line = line.replace(x, "")
            else:
                seen.add(x.lower()); room -= 1
        line = re.sub(r"[ \t]{2,}", " ", line).strip()
        out.append(line)
    desc = "\n".join(out).strip("\n")
    desc = re.sub(r"\n{3,}", "\n\n", desc)
    core = re.sub(r"\W+", " ", main).strip().lower()
    if main and core[:30] not in re.sub(r"\W+", " ", desc[:250]).lower():
        desc = line1 + "\n\n" + desc
    tags = list(tags)
    if main and main.lower() not in [t.lower() for t in tags] and len(main) <= 60:
        tags.insert(0, main)
    return title, desc[:4900], tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", choices=CHANNELS)
    ap.add_argument("--video")
    ap.add_argument("--meta")
    ap.add_argument("--check", action="store_true", help="only check the key reaches both channels")
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--playlist", default="")
    ap.add_argument("--privacy", default="public")
    ap.add_argument("--publish-at", default="", help="UTC time 'YYYY-MM-DDTHH:MM:00Z': upload private now, YouTube publishes then")
    ap.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID", ""))
    ap.add_argument("--artifact", default="facts-video")
    ap.add_argument("--branch", default="", help="Hairat: video.mp4 is on this temp branch")
    ap.add_argument("--delete", default="", help="own token: delete this video id (only with Masab's yes)")
    ap.add_argument("--make-public", default="", help="workbench channels: set this video id public")
    a = ap.parse_args()
    if a.delete and direct(a.channel):
        CUR[0] = a.channel
        r = proxy("DELETE", "/youtube/v3/videos", params=[("id", a.delete, "query")])
        if r.get("status") not in (200, 204):
            raise SystemExit(f"delete failed: {r.get('status')} {str(r.get('data'))[:300]}")
        print("deleted:", a.delete); return
    if a.make_public and direct(a.channel):   # apna token: sirf status badlo (title/language ko haath nahi)
        CUR[0] = a.channel
        r = proxy("PUT", "/youtube/v3/videos", params=[("part", "status", "query")],
                  body={"id": a.make_public, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}})
        if r.get("status") != 200:
            raise SystemExit(f"make public failed: {r.get('status')} {str(r.get('data'))[:400]}")
        print("public:", a.make_public)
        return
    if a.make_public:
        acc = WB_ACCOUNTS[a.channel][0]
        code = ("r, e = run_composio_tool('YOUTUBE_UPDATE_VIDEO', {'video_id': %r, 'privacy_status': 'public'}, account=%r)\n"
                "print('RESULT ' + json.dumps({'err': str(e)[:300] if e else '', 'raw': str(r)[:300]}))") % (a.make_public, acc)
        sess = tool("COMPOSIO_SEARCH_TOOLS", {"queries": [{"use_case": "update youtube video privacy"}], "session": {"generate_id": True}})
        sid = (sess.get("data") or {}).get("session", {}).get("id") or (sess.get("session") or {}).get("id")
        wargs = {"code_to_execute": "import json\n" + code, "thought": "Publish Short"}
        if sid:
            wargs["session_id"] = sid
        out = tool("COMPOSIO_REMOTE_WORKBENCH", wargs)
        stdout = str((out.get("data") or {}).get("stdout", "")) or json.dumps(out)
        line = [l for l in stdout.splitlines() if l.startswith("RESULT ")]
        if not line or json.loads(line[-1][7:]).get("err"):
            raise SystemExit("make public failed: " + stdout[-600:])
        print("public:", a.make_public)
        return
    if a.check:
        print("Composio YouTube (default) channel:", proxy_channel())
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
    title, desc, tags = seo_fix(title, desc, tags)
    total, keep = 0, []
    for t in tags:  # YouTube limit ~500 chars for all tags
        total += len(t) + 3
        if total > 480:
            break
        keep.append(t)

    if a.channel in WB_ACCOUNTS and direct(a.channel):
        CUR[0] = a.channel        # apne token se seedha upload (neeche wala Islami jaisa raasta)
    elif a.channel in WB_ACCOUNTS:
        # Hairat Facts: Composio ka apna upload tool (account hairat-facts); channel ki default language Urdu hai
        vid = upload_hairat(a.run_id, a.artifact, title, desc, keep, a.branch, a.channel, a.privacy)
        out = os.environ.get("GITHUB_OUTPUT")
        if out:
            with open(out, "a") as fh:
                fh.write(f"video_id={vid}\n")
        print(vid)
        return

    chans = proxy_channel()
    if CHANNELS.get(a.channel) and [c[0] for c in chans] != [CHANNELS[a.channel]]:
        raise SystemExit(f"Composio ka YouTube abhi {chans} hai, {a.channel} nahi. Galat channel par upload nahi karunga.")
    size = os.path.getsize(a.video)
    lang, cat = LANG.get(a.channel, ("ur", "27"))
    body = {"snippet": {"title": title, "description": desc, "tags": keep, "categoryId": cat,
                        "defaultLanguage": lang, "defaultAudioLanguage": lang},
            "status": {"privacyStatus": a.privacy, "selfDeclaredMadeForKids": False}}
    if a.publish_at:
        from datetime import datetime, timezone, timedelta
        t = datetime.fromisoformat(a.publish_at.replace("Z", "+00:00"))
        if t > datetime.now(timezone.utc) + timedelta(minutes=15):  # warna abhi public
            body["status"].update(privacyStatus="private", publishAt=t.strftime("%Y-%m-%dT%H:%M:%SZ"))
            print("scheduled for", body["status"]["publishAt"])
    res = proxy("POST", "/upload/youtube/v3/videos", body=body, params=[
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
        pr = proxy("POST", "/youtube/v3/playlistItems", params=[("part", "snippet", "query")],
                   body={"snippet": {"playlistId": a.playlist, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
        print("playlist:", pr.get("status"))

    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as fh:
            fh.write(f"video_id={vid}\n")
            fh.write(f"lang_ok={'yes' if sn.get('defaultAudioLanguage', '').startswith(lang) and sn.get('defaultLanguage', '').startswith(lang) else 'no'}\n")
    print(vid)


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (None, 0):
            print("::error::" + str(e.code).replace("\n", " ")[:900])
        raise
    except Exception:
        import traceback
        print("::error::" + traceback.format_exc()[-900:].replace("\n", " | "))
        raise
