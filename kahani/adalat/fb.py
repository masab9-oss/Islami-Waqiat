#!/usr/bin/env python3
"""Schedules the Sher Ki Adalat videos on that Facebook page, and only there.

    fb.py cover                sets brand/fb_cover.jpg as the page cover
    fb.py check NAME VIDEO     fb_gate.py and duplicate checks, posts nothing
    fb.py post NAME VIDEO      the same checks, then schedules it FB_DELAY_MIN minutes after its YouTube time
    fb.py links                edits posts already on the page (live or scheduled) whose caption differs from fb_captions.json
    fb.py list                 page details and videos, scheduled ones included

Rules of 29 Dec (Masab): 30-40 s, big question first, no YouTube link, AI label, at most 2 a day (fb_gate.py, fb_calendar.py).
The short cut is made with fb_cut.py; the usual way to post it is fb_shorts.json + fb_shorts.yml. Captions: fb_captions.json. YouTube times: uploaded.json. Finished posts: uploaded_fb.json.
"""
import datetime as dt, json, os, subprocess, sys, time

sys.path.insert(0, os.getcwd())
import requests
import dup_guard, fb_calendar, fb_gate, yt_upload as Y

PAGE, NAME_ON_FB = "1491929814007980", "Sher Ki Adalat"
D = "kahani/adalat/"
G = dup_guard.G
REPO = os.environ.get("GITHUB_REPOSITORY", "masab9-oss/islami-waqiat")
DELAY = int(os.environ.get("FB_DELAY_MIN", "15"))


def load(name, default=None):
    p = D + name
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def keywords(name):
    """27 Dec (Masab): search keywords on every Facebook post too, from the video's YouTube title."""
    segs = [x.strip() for x in load("yt_meta.json")[name]["title"].split("|")[1:]]
    return " | ".join(segs + ["Sher ki adalat", "شیر کی عدالت"])


def caption(name):
    """29 Dec (Masab): one question, keywords, 2-3 hashtags, no YouTube link. fb_captions.json text = question line, blank line, hashtags."""
    text = load("fb_captions.json")[name]["text"].strip()
    if "|" not in text:
        head, tags = text.rsplit("\n\n", 1)
        text = f"{head}\n\n{keywords(name)}\n\n{tags}"
    return text


def links(tok):
    import datetime
    for name, x in load("uploaded_fb.json", {}).items():
        if x["at"] < datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"):
            continue   # already public: leave it
        want, now = caption(name), get(tok, x["id"], fields="description").get("description") or ""
        if now.strip() == want:
            print("LINK already there", name)
            continue
        if len(want) > 400:
            raise SystemExit(f"{name}: caption is {len(want)} characters")
        print("LINK", name, len(want), answer(requests.post(G + x["id"], data={"access_token": tok, "description": want}, timeout=60), "edit"))


def page_token():
    acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,name,access_token")
    acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
    for a in acc:
        if a["id"] == PAGE and a["name"] == NAME_ON_FB:
            return a["access_token"]
    raise SystemExit(f"page {NAME_ON_FB} is not in the Facebook connection")


def answer(r, what):
    j = r.json()
    if "error" in j:
        raise SystemExit(f"Facebook {what}: {j['error'].get('message')}")
    return j


def get(tok, path, **q):
    return answer(requests.get(G + path, params={"access_token": tok, **q}, timeout=60), path)


def cover(tok):
    with open(D + "brand/fb_cover.jpg", "rb") as f:
        photo = answer(requests.post(G + PAGE + "/photos", data={"access_token": tok, "published": "false", "no_story": "true"},
                                     files={"source": f}, timeout=120), "photo upload")["id"]
    print("COVER", answer(requests.post(G + PAGE, data={"access_token": tok, "cover": photo, "no_feed_story": "true"}, timeout=60), "cover"))


def on_page(tok):
    return get(tok, PAGE + "/videos", limit=100,
               fields="id,title,description,length,published,scheduled_publish_time,status")["data"]


def host(video, name):
    """Facebook fetches the file from the public release fbtmp (cleaned after 7 days by fb_composio.py)."""
    f = f"/tmp/adalat_{name}_{int(time.time())}.mp4"
    subprocess.check_call(["cp", video, f])
    subprocess.check_call(["gh", "release", "upload", "fbtmp", f, "-R", REPO])
    return f"https://github.com/{REPO}/releases/download/fbtmp/{os.path.basename(f)}"


def reel(args):
    out = Y.tool("COMPOSIO_MULTI_EXECUTE_TOOL", {"tools": [{"tool_slug": "FACEBOOK_PUBLISH_PAGE_REEL", "arguments": args}],
                 "sync_response_to_workbench": False, "thought": "Schedule a video on its Facebook page"})
    resp = (((out.get("data") or {}).get("results") or [{}])[0]).get("response") or {}
    if not resp.get("successful"):
        raise SystemExit(f"reel failed: {json.dumps(resp)[:500]}")
    return resp.get("data") or {}


def main():
    cmd = sys.argv[1]
    tok = page_token()
    if cmd == "cover":
        return cover(tok)
    if cmd == "links":
        return links(tok)
    have = on_page(tok)
    if cmd == "list":
        p = get(tok, PAGE, fields="name,about,description,website,cover,category,picture{is_silhouette}")
        print("PAGE", p["name"], "|", p.get("category"), "| about:", p.get("about"), "| website:", p.get("website"), "| description:",
              bool(p.get("description")), "| cover:", bool(p.get("cover")), "| picture:", not p["picture"]["data"]["is_silhouette"])
        # the page's video list leaves out scheduled Reels, so ask for ours by id as well
        shown = {v["id"] for v in have}
        have += [get(tok, x["id"], fields="id,description,length,published,scheduled_publish_time,status")
                 for x in load("uploaded_fb.json", {}).values() if x["id"] not in shown]
        for v in have:
            t = v.get("scheduled_publish_time")
            t = t if not isinstance(t, int) else dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat()
            print("ON PAGE", v["id"], "published" if v.get("published") else "not published", t,
                  (v.get("status") or {}).get("video_status"), v.get("length"), " / ".join((v.get("description") or "").split("\n")[:2]))
        return
    name, video = sys.argv[2], sys.argv[3]
    cap, done = load("fb_captions.json")[name], load("uploaded_fb.json", {})
    text = caption(name)
    first = dup_guard.norm(text)
    bad = fb_gate.check(video, text)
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
    print("CHECK", name, f"{dur:.1f}s", at.isoformat(), "caption", len(text), "->", "; ".join(bad) or "OK")
    if bad:
        sys.exit(1)
    if cmd != "post":
        return
    r = reel({"page_id": PAGE, "file_url": host(video, name), "description": text, "title": cap["title"],
              "video_state": "SCHEDULED", "scheduled_publish_time": int(at.timestamp()), "is_ai_generated": True})
    fb_calendar.add(PAGE, at.timestamp(), name) if (r.get("id") or r.get("video_id") or (r.get("data") or {}).get("id")) else None
    vid = r.get("id") or r.get("video_id") or (r.get("data") or {}).get("id")
    if not vid:
        raise SystemExit("no video id: " + json.dumps(r)[:300])
    done[name] = {"id": vid, "at": at.isoformat().replace("+00:00", "Z")}
    json.dump(done, open(D + "uploaded_fb.json", "w"), indent=1)
    print("SCHEDULED", name, vid, done[name]["at"])


main()
