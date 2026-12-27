#!/usr/bin/env python3
"""Post a video to the NEW Islamic Waqiat Facebook page through Composio (no page token needed).

15 Dec 2026: old page was blocked; new page "Islamic Waqiat" (islamic.waqiat.912600,
id 1560061957181011). Composio's Facebook connection (Masab's account) manages it.

python fb_composio.py <video.mp4> <caption_file> [title]
  env COMPOSIO_API_KEY (required), FB_AT = ISO UTC time to schedule (optional, else now),
      FB_URL = already public direct URL of the video (optional, e.g. Seerah release asset).
Short vertical video (<=90s) -> Reel. Longer -> normal page video.
Without FB_URL the file is put on release "fbtmp" (public repo) so Facebook can fetch it;
assets older than 7 days (IG queue posts days later) there are deleted on every run.
"""
import datetime as dt, json, os, re, subprocess, sys, time
import requests
import yt_upload as Y   # Composio MCP helper (tool())
import fb_gate

PAGE = os.environ.get("FB_PAGE_ID", "1560061957181011")
REPO = os.environ.get("GH_REPO", "masab9-oss/Islami-Waqiat")
V = sys.argv[1]
CAP = open(sys.argv[2], encoding="utf-8").read().strip()
TITLE = (sys.argv[3] if len(sys.argv) > 3 else "") or CAP.splitlines()[0]


def tg(text):
    tok, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tok and chat:
        try:
            requests.post(f"https://api.telegram.org/bot{tok}/sendMessage",
                          data={"chat_id": chat, "text": text}, timeout=30)
        except Exception:
            pass


def probe():
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height:format=duration", "-of", "json", V])
    j = json.loads(out)
    s = j["streams"][0]
    return float(j["format"]["duration"]), s["width"], s["height"]


def host():
    """Public direct URL for the file (release fbtmp)."""
    if os.environ.get("FB_URL"):
        return os.environ["FB_URL"]
    gh = lambda *a: subprocess.run(["gh", *a], capture_output=True, text=True)
    if gh("release", "view", "fbtmp", "-R", REPO).returncode:
        gh("release", "create", "fbtmp", "-R", REPO, "--title", "FB temp",
           "--notes", "Temporary copies for Facebook to fetch. Auto-cleaned.")
    # purane (2 din+) temp files hatao
    r = gh("api", f"repos/{REPO}/releases/tags/fbtmp", "-q",
           '.assets[]|"\\(.id) \\(.created_at)"')
    cut = (dt.datetime.utcnow() - dt.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for line in r.stdout.split("\n"):
        if line.strip() and line.split()[1] < cut:
            gh("api", "-X", "DELETE", f"repos/{REPO}/releases/assets/{line.split()[0]}")
    name = f"fb_{os.environ.get('GITHUB_RUN_ID', int(time.time()))}_{int(time.time())}.mp4"
    tmp = os.path.join(os.path.dirname(os.path.abspath(V)), name)
    subprocess.check_call(["cp", V, tmp])
    u = gh("release", "upload", "fbtmp", tmp, "-R", REPO, "--clobber")
    if u.returncode:
        raise SystemExit("fbtmp upload failed: " + u.stderr[-300:])
    return f"https://github.com/{REPO}/releases/download/fbtmp/{name}"


def run(slug, args):
    out = Y.tool("COMPOSIO_MULTI_EXECUTE_TOOL", {"tools": [{"tool_slug": slug, "arguments": args}],
               "sync_response_to_workbench": False, "thought": "Post Islami Waqiat video to Facebook page"})
    res = ((out.get("data") or {}).get("results") or [{}])[0]
    resp = res.get("response") or {}
    if not resp.get("successful"):
        raise SystemExit(f"{slug} failed: {json.dumps(res)[:500]}")
    return resp.get("data") or {}


def short_caption(c):
    """Pehli line + YouTube links + sawal (comments ke liye) + follow + 3 Urdu hashtags, 400 se kam.
    27 Dec (Masab, Pakistan/India audience): caption Urdu mein, 2-3 Urdu hashtags, aakhir mein sawal."""
    ls = [l.strip() for l in c.splitlines() if l.strip()]
    first = ls[0] if ls else TITLE
    links, seen = [], set()
    for l in ls[1:]:
        u = re.search(r"https?://\S*youtu\S*", l)
        if u and u.group(0) not in seen:
            seen.add(u.group(0)); links.append(l)
    links = links[:2]
    seerah = re.search(r"سیرت|seerat|seerah|qist|قسط", c, re.I)
    tags = "#SeeratUnNabi #UrduIslamicStory #IslamicWaqiat" if seerah else "#IslamicWaqiat #UrduIslamicStory #HadithUrdu"
    kw = ("Seerat un Nabi ﷺ Urdu | سیرت النبی | Islami waqiat" if seerah else "Islami waqiat Urdu | اسلامی واقعات | Sahaba ke waqiat")
    ask = "کیا آپ نے یہ واقعہ پہلے سنا تھا؟ کمنٹ میں بتائیں 👇\nFollow karein, roz naya waqia 🌙"
    build = lambda: "\n\n".join([first] + (["\n".join(links)] if links else []) + [kw, ask, tags])   # 27 Dec: search keywords (Urdu + Roman)
    out = build()
    while len(out) > 400 and links:
        links = links[:-1]
        out = build()
    return out[:400]


def ig_queue(url, ts):
    """15 Dec: Instagram ke liye apni file ka URL (FB ka 'source' URL Instagram par ERROR deta hai)."""
    try:
        p = "long/ig_queue.json"
        subprocess.run(["git", "pull", "-q", "--rebase"], capture_output=True)
        q = json.load(open(p)) if os.path.exists(p) else []
        q.append({"url": url, "at": int(ts or time.time()), "title": TITLE, "caption": CAP})
        json.dump(q[-30:], open(p, "w"), ensure_ascii=False, indent=1)
        for c in (["git", "add", p], ["git", "-c", "user.name=bot", "-c", "user.email=bot@users.noreply.github.com",
                  "commit", "-qm", "IG queue"], ["git", "pull", "-q", "--rebase"], ["git", "push", "-q"]):
            subprocess.run(c, capture_output=True)
    except Exception as e:
        print("ig queue fail", e)


def main():
    if not Y.KEY:
        tg("⚠️ Facebook: COMPOSIO_API_KEY nahi mila, post nahi hui."); sys.exit(0)
    dur, w, h = probe()
    at = os.environ.get("FB_AT", "").strip()
    ts = None
    if at:
        t = dt.datetime.fromisoformat(at.replace("Z", "+00:00"))
        ts = int(t.timestamp())
        if ts < time.time() + 15 * 60:   # Facebook: kam az kam 10 min aage
            ts = None
    # 15 Dec: chhota caption (<400) + PAKKI JAANCH; fail = post nahi
    global CAP
    CAP = short_caption(CAP)
    bad = fb_gate.check(V, CAP) if os.path.exists(V) else ["video file nahi"]
    if bad:
        raise SystemExit("jaanch fail, post NAHI ki: " + "; ".join(bad))
    import dup_guard   # Masab 20 Dec: duplicate Reel/video kabhi nahi
    why = dup_guard.duplicate("fb", TITLE, CAP, V)
    if why:
        tg(f"⛔ Facebook: DUPLICATE roki, post nahi ki: {why}")
        print("duplicate:", why); sys.exit(0)
    url = host()
    print(f"duration {dur:.0f}s {w}x{h}, url {url}, at {ts}")
    if dur <= 90 and h > w:
        a = {"page_id": PAGE, "file_url": url, "description": CAP, "title": TITLE[:250],
             "video_state": "SCHEDULED" if ts else "PUBLISHED"}
        if ts:
            a["scheduled_publish_time"] = ts
        d = run("FACEBOOK_PUBLISH_PAGE_REEL", a)
        kind = "Reel"
    else:
        a = {"page_id": PAGE, "file_url": url, "description": CAP, "title": TITLE[:250]}
        if ts:
            a.update(published=False, scheduled_publish_time=ts)
        d = run("FACEBOOK_CREATE_VIDEO_POST", a)
        kind = "Video"
    vid = d.get("id") or d.get("video_id") or (d.get("data") or {}).get("id") or ""
    if not vid:
        raise SystemExit("Facebook: video id nahi mili: " + json.dumps(d)[:300])
    dup_guard.record("fb", TITLE, CAP, V)
    if kind == "Reel":
        ig_queue(url, ts)
    when = dt.datetime.utcfromtimestamp(ts).strftime("%d %b %H:%M UTC") if ts else "abhi"
    print("posted", kind, vid, when)
    tg(f"✅ Facebook (Islamic Waqiat page) par {kind} {'schedule' if ts else 'post'} ho gai ({when})\n{TITLE}")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (0, None):
            tg(f"❌ Facebook post fail hua: {e}")
        raise
