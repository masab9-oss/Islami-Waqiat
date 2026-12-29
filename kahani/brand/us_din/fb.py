#!/usr/bin/env python3
"""Schedules the "Us Din Kya Hua Tha" stories on that story page, and only there.

    fb.py check NAME VIDEO     fb_gate.py and duplicate checks, posts nothing
    fb.py post NAME VIDEO      the same checks, then schedules it FB_DELAY_MIN minutes after its YouTube time
    fb.py list                 what the page has, scheduled posts included
    fb.py links [NAME..]       puts the caption from fb_captions.json on posts already on the page (edits in place)
    fb.py cover                sets fb_cover.jpg as the page's cover picture (Composio has no tool for this)

Rules of 29 Dec (Masab): 30-40 s, big question first, no YouTube link, AI label, at most 2 a day (fb_gate.py, fb_calendar.py).
The short cut is made with fb_cut.py; the usual way to post it is fb_shorts.json + fb_shorts.yml. Captions: fb_captions.json.
YouTube ids and times: uploaded.json. Finished posts: uploaded_fb.json.
"""
import datetime as dt, json, os, re, subprocess, sys, time

sys.path.insert(0, os.getcwd())
import requests
import dup_guard, fb_calendar, fb_gate, yt_upload as Y

PAGE, NAME_ON_FB = "1589723437550167", "Us Din Kya Hua Tha"
D = "kahani/brand/us_din/"
G = dup_guard.G
REPO = os.environ.get("GITHUB_REPOSITORY", "masab9-oss/Islami-Waqiat")
DELAY = int(os.environ.get("FB_DELAY_MIN", "15"))


def load(name, default=None):
    p = D + name
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def page_token():
    acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,name,access_token")
    acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
    for a in acc:
        if a["id"] == PAGE and a["name"] == NAME_ON_FB:
            return a["access_token"]
    raise SystemExit(f"page {NAME_ON_FB} is not in the Facebook connection")


def get(tok, path, **q):
    r = requests.get(G + path, params={"access_token": tok, **q}, timeout=60).json()
    if "error" in r:
        raise SystemExit(f"Facebook {path}: {r['error'].get('message')}")
    return r


def on_page(tok):
    """The /videos list leaves scheduled ones out, so the recorded ones are read by id too."""
    f = "id,title,description,length,published,scheduled_publish_time,status,permalink_url"
    have = get(tok, PAGE + "/videos", limit=100, fields=f)["data"]
    ids = {v["id"] for v in have}
    return have + [get(tok, d["id"], fields=f) for d in load("uploaded_fb.json", {}).values() if d["id"] not in ids]


def keywords(name):
    """27 Dec (Masab): search keywords on every Facebook post, from the video's YouTube title."""
    segs = [x.strip() for x in load("yt_meta.json")[name]["title"].split("|")[1:] if not re.search(r"part", x, re.I)]
    return " | ".join(segs + ["اردو کہانی", "Us Din Kya Hua Tha"])


def caption(name):
    """29 Dec (Masab): one question, keywords, 2-3 hashtags, no YouTube link. fb_captions.json text = question line, blank line, hashtags."""
    text = load("fb_captions.json")[name]["text"].strip()
    if "|" not in text:
        head, tags = text.rsplit("\n\n", 1)
        text = f"{head}\n\n{keywords(name)}\n\n{tags}"
    return text


def links(tok, names):
    """Changes only the text. Stops at once if a post's time or state is not what it was before."""
    f = "description,published,scheduled_publish_time"
    for name, d in load("uploaded_fb.json").items():
        if names and name not in names:
            continue
        if d["at"] < time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()):
            continue   # already public: leave it
        text, before = caption(name), get(tok, d["id"], fields=f)
        if (before.get("description") or "").strip() != text:
            r = requests.post(G + d["id"], data={"access_token": tok, "description": text}, timeout=60).json()
            if not r.get("success"):
                raise SystemExit(f"{name}: {(r.get('error') or {}).get('message') or r}")
            time.sleep(8)
        now = get(tok, d["id"], fields=f)
        same = all(now.get(k) == before.get(k) for k in ("published", "scheduled_publish_time"))
        ok = same and (now.get("description") or "").strip() == text
        print("LINK", name, d["id"], len(text), "OK" if ok else f"PROBLEM before={before} now={now}")
        if not ok:
            sys.exit(1)


def host(video, name):
    """Facebook fetches the file from the public release fbtmp (cleaned after 7 days by fb_composio.py)."""
    f = f"/tmp/usdin_{name}_{int(time.time())}.mp4"
    subprocess.check_call(["cp", video, f])
    if subprocess.run(["gh", "release", "view", "fbtmp", "-R", REPO], capture_output=True).returncode:
        subprocess.check_call(["gh", "release", "create", "fbtmp", "-R", REPO, "--title", "FB temp",
                               "--notes", "Temporary copies for Facebook to fetch. Auto-cleaned."])
    subprocess.check_call(["gh", "release", "upload", "fbtmp", f, "-R", REPO])
    return f"https://github.com/{REPO}/releases/download/fbtmp/{os.path.basename(f)}"


def no_dark_start(video):
    """The stories fade in from black over 0.3 s, which fb_gate.py refuses: hold the first full frame instead. Sound untouched."""
    out = video[:-4] + "_fb.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf",
                           "trim=start_frame=11,setpts=PTS-STARTPTS,tpad=start=11:start_mode=clone",
                           "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p",
                           "-c:a", "copy", "-movflags", "+faststart", out])
    return out


def execute(slug, args):
    out = Y.tool("COMPOSIO_MULTI_EXECUTE_TOOL", {"tools": [{"tool_slug": slug, "arguments": args}],
                 "sync_response_to_workbench": False, "thought": "Schedule a story on its Facebook page"})
    resp = (((out.get("data") or {}).get("results") or [{}])[0]).get("response") or {}
    if not resp.get("successful"):
        raise SystemExit(f"{slug} failed: {json.dumps(resp)[:500]}")
    return resp.get("data") or {}


def main():
    cmd = sys.argv[1]
    tok = page_token()
    if cmd == "links":
        return links(tok, sys.argv[2:])
    have = on_page(tok)
    if cmd == "cover":
        r = requests.post(G + PAGE + "/photos", data={"access_token": tok, "published": "false"},
                          files={"source": open(D + "fb_cover.jpg", "rb")}, timeout=120).json()
        if "id" not in r:
            raise SystemExit(f"cover upload: {(r.get('error') or {}).get('message')}")
        r = requests.post(G + PAGE, data={"access_token": tok, "cover": r["id"], "no_feed_story": "true"}, timeout=60).json()
        if not r.get("success"):
            raise SystemExit(f"cover: {(r.get('error') or {}).get('message')}")
        time.sleep(10)
        print("COVER", (get(tok, PAGE, fields="cover").get("cover") or {}).get("id"))
        return
    if cmd == "list":
        for v in have:
            t = v.get("scheduled_publish_time")
            t = t if not isinstance(t, int) else dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat()
            print("ON PAGE", v["id"], "published" if v.get("published") else "not published", t,
                  (v.get("status") or {}).get("video_status"), v.get("length"),
                  (v.get("description") or "").split("\n")[0], "|", *re.findall(r"https://youtu\.be/\S+", v.get("description") or "") or ["NO LINK"])
        return
    name, video = sys.argv[2], no_dark_start(sys.argv[3])
    cap, done = {**load("fb_captions.json")[name], "text": caption(name)}, load("uploaded_fb.json", {})
    first = dup_guard.norm(cap["text"])
    bad = fb_gate.check(video, cap["text"])
    if name in done:
        bad.append("already in uploaded_fb.json")
    if any(first in (dup_guard.norm(v.get("description")), dup_guard.norm(v.get("title"))) for v in have):
        bad.append("already on the page")
    at = dt.datetime.fromisoformat(load("uploaded.json")[name]["at"].replace("Z", "+00:00")) + dt.timedelta(minutes=DELAY)
    if at.timestamp() < time.time() + 20 * 60:
        bad.append(f"{at.isoformat()} is too soon to schedule")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]))
    if len([k for k in fb_calendar.names(PAGE, at.timestamp()) if k != name]) >= fb_calendar.MAX:
        bad.append("page already has 2 that day")
    print("CHECK", name, f"{dur:.1f}s", at.isoformat(), "caption", len(cap["text"]), "->", "; ".join(bad) or "OK")
    if bad:
        sys.exit(1)
    if cmd != "post":
        return
    a = {"page_id": PAGE, "file_url": host(video, name), "description": cap["text"], "title": cap["title"],
         "scheduled_publish_time": int(at.timestamp())}
    r = execute("FACEBOOK_PUBLISH_PAGE_REEL", {**a, "video_state": "SCHEDULED", "is_ai_generated": True})
    vid = r.get("id") or r.get("video_id") or (r.get("data") or {}).get("id")
    if not vid:
        raise SystemExit("no video id: " + json.dumps(r)[:300])
    fb_calendar.add(PAGE, at.timestamp(), name)
    done[name] = {"id": vid, "at": at.isoformat().replace("+00:00", "Z")}
    json.dump(done, open(D + "uploaded_fb.json", "w"), indent=1)
    print("SCHEDULED", name, vid, done[name]["at"])


main()
