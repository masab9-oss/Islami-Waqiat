#!/usr/bin/env python3
"""Post a video to the Facebook page, then tell Telegram.

python fb_post.py <video.mp4> <caption_file> [title]
Short vertical video (<=90s) -> Reel. Anything longer -> normal page video.
Skips quietly (with a Telegram note) if PAGE_TOKEN / PAGE_ID are missing.
"""
import json, os, subprocess, sys, urllib.parse, urllib.request
import requests

V = sys.argv[1]
CAP = open(sys.argv[2], encoding="utf-8").read().strip()
TITLE = sys.argv[3] if len(sys.argv) > 3 else ""
T = os.environ.get("PAGE_TOKEN", "").strip()
P = os.environ.get("PAGE_ID", "").strip()
API = "https://graph.facebook.com/v21.0"


def tg(text):
    tok, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tok and chat:
        requests.post(f"https://api.telegram.org/bot{tok}/sendMessage",
                      data={"chat_id": chat, "text": text}, timeout=30)


if not (T and P):
    tg("⚠️ Facebook par video nahi gai: Islami-Waqiat repo mein PAGE_ID / PAGE_TOKEN secret nahi hai.")
    print("no page secrets, skipping"); sys.exit(0)


def probe():
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height:format=duration", "-of", "json", V])
    j = json.loads(out)
    s = j["streams"][0]
    return float(j["format"]["duration"]), s["width"], s["height"]


def ok(r):
    j = r.json()
    if r.status_code >= 400 or "error" in j:
        raise SystemExit(f"Facebook error: {j.get('error', j)}")
    return j


def reel():
    s = ok(requests.post(f"{API}/{P}/video_reels", data={"upload_phase": "start", "access_token": T}, timeout=60))
    vid = s["video_id"]
    with open(V, "rb") as f:
        ok(requests.post(s.get("upload_url") or f"https://rupload.facebook.com/video-upload/v21.0/{vid}",
            data=f.read(), headers={"Authorization": "OAuth " + T, "offset": "0",
            "file_size": str(os.path.getsize(V))}, timeout=600))
    ok(requests.post(f"{API}/{P}/video_reels", data={"upload_phase": "finish", "video_id": vid,
        "video_state": "PUBLISHED", "description": CAP, "access_token": T}, timeout=120))
    return vid, "Reel", f"https://www.facebook.com/reel/{vid}"


def page_video():
    G = "https://graph-video.facebook.com/v21.0"
    size = os.path.getsize(V)
    s = ok(requests.post(f"{G}/{P}/videos", data={"upload_phase": "start", "file_size": size,
        "access_token": T}, timeout=60))
    sess, vid = s["upload_session_id"], s["video_id"]
    start, end = int(s["start_offset"]), int(s["end_offset"])
    with open(V, "rb") as f:
        while start < end:
            f.seek(start)
            chunk = f.read(end - start)
            r = ok(requests.post(f"{G}/{P}/videos", data={"upload_phase": "transfer",
                "upload_session_id": sess, "start_offset": start, "access_token": T},
                files={"video_file_chunk": ("chunk", chunk)}, timeout=600))
            start, end = int(r["start_offset"]), int(r["end_offset"])
            print("uploaded", start, "/", size)
    ok(requests.post(f"{G}/{P}/videos", data={"upload_phase": "finish", "upload_session_id": sess,
        "title": TITLE[:250], "description": CAP, "published": "true", "access_token": T}, timeout=120))
    return vid, "Video", f"https://www.facebook.com/{P}/videos/{vid}"


dur, w, h = probe()
print(f"duration {dur:.0f}s size {w}x{h}")
try:
    vid, kind, link = reel() if (dur <= 90 and h > w) else page_video()
except SystemExit as e:
    tg(f"❌ Facebook post fail hua: {e}")
    raise
print("posted", kind, vid)
name = TITLE or CAP.splitlines()[0]
tg(f"✅ Facebook page par {kind} post ho gai ({dur/60:.1f} min)\n{name}\n{link}")
