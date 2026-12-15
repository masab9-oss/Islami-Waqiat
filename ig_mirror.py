#!/usr/bin/env python3
"""Facebook page (Islamic Waqiat) ki nayi Reel -> Instagram @IslamiWaqiat9 par wahi Reel.

15 Dec 2026 (Masab): Instagram par bhi wahi kaam. Instagram API schedule nahi karti, is liye
ig_mirror.yml FB ke Reel waqt (10:00 / 15:43 UTC) ke thori der baad chalta hai aur jo FB Reel
public ho chuki aur Instagram par nahi gai, us mein se sab se purani EK daalta hai (burst nahi).
Sirf Reels (<=90 s, khari video); lambi qisten YouTube/FB par hi (link bio mein).
Needs COMPOSIO_API_KEY (Composio Instagram connection "islami-waqiat-ig").
State: long/ig_done.json (FB video ids jo Instagram par ja chuki).
"""
import json, os, sys, time
import requests
import yt_upload as Y

PAGE = "1560061957181011"
DONE = "long/ig_done.json"
SINCE = "2026-12-15T10:47:00+0000"   # pehli sahi (naye format wali) FB Reel


def tg(t):
    tok, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tok and chat:
        try:
            requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", data={"chat_id": chat, "text": t}, timeout=30)
        except Exception:
            pass


def run(slug, args):
    out = Y.tool("COMPOSIO_MULTI_EXECUTE_TOOL", {"tools": [{"tool_slug": slug, "arguments": args}],
               "sync_response_to_workbench": False, "thought": "Mirror Islami Waqiat reel to Instagram"})
    res = ((out.get("data") or {}).get("results") or [{}])[0]
    resp = res.get("response") or {}
    if not resp.get("successful"):
        raise SystemExit(f"{slug} failed: {json.dumps(res)[:500]}")
    return resp.get("data") or {}


def main():
    if not Y.KEY:
        print("no COMPOSIO_API_KEY"); return
    done = json.load(open(DONE)) if os.path.exists(DONE) else []
    d = run("FACEBOOK_GET_PAGE_VIDEOS", {"page_id": PAGE, "limit": 25,
            "fields": "id,created_time,description,title,length,source,published"})
    vids = [v for v in d.get("data", []) if v.get("published", True) and v.get("source")
            and float(v.get("length") or 999) <= 90 and v["id"] not in done and v["created_time"] >= SINCE]
    if not vids:
        print("Instagram: koi nayi Reel nahi"); return
    v = sorted(vids, key=lambda x: x["created_time"])[0]
    cap = (v.get("description") or v.get("title") or "").replace("Like, share aur page follow karein", "Like, share aur follow karein")
    cap = cap.replace("Poori video YouTube par:", "Poori video YouTube par (link bio mein):")
    c = run("INSTAGRAM_POST_IG_USER_MEDIA", {"ig_user_id": "me", "video_url": v["source"], "media_type": "REELS",
            "caption": cap[:2100], "share_to_feed": True, "thumb_offset": 1500})
    cid = c.get("id") or (c.get("data") or {}).get("id")
    if not cid:
        raise SystemExit("Instagram container id nahi mili: " + json.dumps(c)[:300])
    p = run("INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH", {"ig_user_id": "me", "creation_id": str(cid), "max_wait_seconds": 300})
    mid = p.get("id") or (p.get("data") or {}).get("id")
    done.append(v["id"])
    json.dump(done, open(DONE, "w"))
    print("Instagram reel", mid, "from FB", v["id"])
    tg(f"✅ Instagram (@IslamiWaqiat9) par Reel gai\n{(v.get('title') or cap.splitlines()[0])[:120]}")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (0, None):
            tg(f"❌ Instagram Reel fail: {str(e)[:300]}")
        raise
