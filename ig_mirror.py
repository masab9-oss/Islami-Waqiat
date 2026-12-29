#!/usr/bin/env python3
"""Facebook page (Islamic Waqiat) ki nayi Reel -> Instagram @IslamiWaqiat9 par wahi Reel.

15 Dec 2026 (Masab): Instagram par bhi wahi kaam. Instagram API schedule nahi karti, is liye
ig_mirror.yml FB ke Reel waqt (10:00 / 15:43 UTC) ke thori der baad chalta hai aur jo FB Reel
public ho chuki aur Instagram par nahi gai, us mein se sab se purani EK daalta hai (burst nahi).
Sirf Reels (<=90 s, khari video); lambi qisten YouTube/FB par hi (link bio mein).
Needs COMPOSIO_API_KEY (Composio Instagram connection "islami-waqiat-ig").
State: long/ig_done.json (FB video ids jo Instagram par ja chuki).
"""
import json, os, re, sys, time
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
    if os.path.exists("long/fb_pause.txt"):
        print("paused (nasheed copyright)"); return
    done = json.load(open(DONE)) if os.path.exists(DONE) else []
    # 16 Dec: do Reels ke beech kam az kam 2 ghante (burst nahi); IG_FORCE=1 (haath se) chhod deta hai
    h = time.gmtime().tm_hour   # 27 Dec Masab: sirf jab Pakistan/India jaag rahe hon (12 PM - 12 AM PKT = 07-19 UTC)
    if not 7 <= h < 19 and os.environ.get("IG_FORCE") != "1":
        print("raat hai Pakistan/India mein: IG post baad mein"); return
    last = float(open("long/ig_last.txt").read().strip() or 0) if os.path.exists("long/ig_last.txt") else 0
    if time.time() - last < 100 * 60 and os.environ.get("IG_FORCE") != "1":   # 25 Dec: 100 min so the 2-hourly run is never skipped
        print("Instagram: pichli Reel ko 2 ghante nahi hue"); return
    # 15 Dec: FB ka 'source' URL (dash, bina awaz) Instagram par ERROR deta tha. Ab fb_composio.py
    # har Reel ki apni file ka URL long/ig_queue.json mein rakhta hai; jis ka waqt aa gaya, us mein se ek.
    q = json.load(open("long/ig_queue.json")) if os.path.exists("long/ig_queue.json") else []
    ready = [x for x in q if x["at"] <= time.time() + 120 and x["url"] not in done
             and x.get("title", "") not in done]   # same Reel dobara nahi (title se bhi)
    if not ready:
        print("Instagram: koi nayi Reel nahi"); return
    # 20 Dec: Seerah Reels hamesha qist/hissa ke order mein (20 Dec qist 6 ka hissa 2 hissa 1 se pehle gaya), phir baqi
    seer = [x for x in ready if re.search(r"seerat|qist|سیرت", (x.get("title", "") + x.get("caption", "")), re.I)]
    v = sorted(seer or ready, key=lambda x: x["at"])[0]
    cap = v.get("caption") or v.get("title") or ""
    import dup_guard   # Masab 20 Dec: duplicate Reel kabhi nahi
    why = dup_guard.duplicate("ig", v.get("title", ""), cap)
    if why:
        done += [v["url"], v.get("title", "")]; json.dump(done, open(DONE, "w"))
        tg("⛔ Instagram: DUPLICATE roki, post nahi ki: " + why); print("duplicate:", why); return
    cap = cap.replace("Like, share aur page follow karein", "Like, share aur follow karein")
    cap = cap.replace("Poori video YouTube par:", "Poori video YouTube par (link bio mein):")
    cap = cap.replace("Poori qist YouTube par dekhein:", "Poori qist YouTube par dekhein (link bio mein bhi):")
    v["id"], v["source"] = v["url"], v["url"]
    try:   # github release link redirect karta hai: Instagram ko seedha (signed) file URL do
        v["source"] = requests.head(v["url"], allow_redirects=True, timeout=30).url or v["url"]
    except Exception:
        pass
    # PAKKI JAANCH (15 Dec): file utaar kar check, fail = post nahi
    import fb_gate
    tmp = "/tmp/ig_check.mp4"
    open(tmp, "wb").write(requests.get(v["source"], timeout=300).content)
    bad = fb_gate.check(tmp, cap, strict=v["at"] >= 1798502400)   # 29 Dec se naye usool
    if bad:
        done.append(v["id"]); json.dump(done, open(DONE, "w"))
        raise SystemExit("jaanch fail, Instagram par NAHI dali: " + "; ".join(bad))
    c = run("INSTAGRAM_POST_IG_USER_MEDIA", {"ig_user_id": "me", "video_url": v["source"], "media_type": "REELS",
            "caption": cap[:2100], "share_to_feed": True, "thumb_offset": 1500, "is_ai_generated": True})
    cid = c.get("id") or (c.get("data") or {}).get("id")
    if not cid:
        raise SystemExit("Instagram container id nahi mili: " + json.dumps(c)[:300])
    p = run("INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH", {"ig_user_id": "me", "creation_id": str(cid), "max_wait_seconds": 300})
    mid = p.get("id") or (p.get("data") or {}).get("id")
    done += [v["id"], v.get("title", "")]
    json.dump(done, open(DONE, "w"))
    dup_guard.record("ig", v.get("title", ""), cap)
    open("long/ig_last.txt", "w").write(str(int(time.time())))
    print("Instagram reel", mid, "from FB", v["id"])
    tg(f"✅ Instagram (@IslamiWaqiat9) par Reel gai\n{(v.get('title') or cap.splitlines()[0])[:120]}")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (0, None):
            tg(f"❌ Instagram Reel fail: {str(e)[:300]}")
        raise
