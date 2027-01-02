#!/usr/bin/env python3
"""29 Dec (Masab): puts the 30-40 s versions on the four Facebook pages in place of the long videos still scheduled.
    fb_shorts.py check|post [NAME ...]       plan = fb_shorts.json, videos = branch fb-shorts
Nothing is deleted: the long versions still waiting are only moved to HOLD, far ahead, until Masab says what to do with them.
One item: old posts must still be unpublished -> fb_gate -> old ones to HOLD -> new Reel with AI label -> read back."""
import datetime as dt, json, os, subprocess, sys, time
import requests
import dup_guard, fb_calendar, fb_gate, nasheed_bed, yt_upload as Y
G, HOLD = dup_guard.G, "2027-01-22T15:00:00Z"
# the exact commit, not the branch name: GitHub serves a replaced file from its cache for some minutes
HEAD = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/fb-shorts"], text=True).split()[0]
RAW = f"https://raw.githubusercontent.com/masab9-oss/Islami-Waqiat/{HEAD}/"
NASHEED = {"1589723437550167", "1598469720011874", "1560061957181011"}      # Us Din, Dimag Lagao (Masab 30 Dec), Islamic Waqiat (1 Jan): never without the low nasheed
ts = lambda x: int(dt.datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp())
mode, only = sys.argv[1], sys.argv[2:]
acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,name,access_token&limit=100")
raw, acc = acc, acc if isinstance(acc, list) else (acc or {}).get("data", [])
tok = {a["id"]: a["access_token"] for a in acc if a.get("access_token")}
print("pages:", [(a["id"], a.get("name")) for a in acc] or ("none", (raw.get("error") or list(raw)) if isinstance(raw, dict) else type(raw).__name__), flush=True)
plan = json.load(open("fb_shorts.json", encoding="utf-8"))
F = "published,scheduled_publish_time,description,length,status"
get = lambda i, p: requests.get(G + i, params={"access_token": tok[p], "fields": F}, timeout=60).json()


def when(v):
    t = v.get("scheduled_publish_time")
    return None if not t else t if isinstance(t, int) else int(dt.datetime.strptime(t, "%Y-%m-%dT%H:%M:%S%z").timestamp())


def move(i, p, to):
    r = requests.post(G + i, data={"access_token": tok[p], "scheduled_publish_time": to}, timeout=60).json()
    time.sleep(4); now = get(i, p)
    ok = when(now) == to and now.get("published") is not True
    print("   move", i, dt.datetime.fromtimestamp(to, dt.timezone.utc), "OK" if ok else f"PROBLEM {r} {now}", flush=True)
    return ok


failed = 0
for x in plan:
    n, p = x["name"], x["page"]
    if x.get("id") and n in only and mode == "check" and p in tok:      # named + already posted: only read it back
        v = get(x["id"], p); print("## status", n, x["at"], "|", v.get("published"), v.get("scheduled_publish_time"), v.get("length"), (v.get("error") or {}).get("message", ""), flush=True)
    if (only and n not in only) or x.get("id"):
        continue
    print("##", n, x["at"], flush=True)
    f = f"/tmp/{n}.mp4"; open(f, "wb").write(requests.get(RAW + n + ".mp4", timeout=300).content)
    bad = fb_gate.check(f, x["caption"], full=x.get("full", False))      # "full": a whole episode, only where Masab asked for it
    if p in NASHEED and not nasheed_bed.has(f):
        bad.append("no nasheed behind it (nasheed_bed.py)")
    if ts(x["at"]) < time.time() + 15 * 60:
        bad.append("time is too soon")
    if len([k for k in fb_calendar.names(p, ts(x["at"])) if k.split()[-1] != n]) >= fb_calendar.MAX:
        bad.append("page already has 2 that day")
    old = {i: get(i, p) for i in x["old"]}
    for i, v in old.items():
        print("   old", i, v.get("published"), v.get("scheduled_publish_time"), v.get("length"), (v.get("description") or "")[:50].replace("\n", " "), (v.get("error") or {}).get("message", ""))
        if v.get("published") is not False or not when(v):
            bad.append(f"old post {i} is not waiting any more")
    print("   check", bad or "OK", "| caption", len(x["caption"]), flush=True)
    if bad:
        failed += 1; continue
    if mode != "post":
        continue
    if not all([move(i, p, ts(HOLD)) for i in old]):
        for i, v in old.items(): move(i, p, when(v))
        failed += 1; continue
    out = Y.tool("COMPOSIO_MULTI_EXECUTE_TOOL", {"tools": [{"tool_slug": "FACEBOOK_PUBLISH_PAGE_REEL", "arguments": {
        "page_id": p, "file_url": RAW + n + ".mp4", "description": x["caption"], "title": x["caption"].split("\n")[0][:250], "video_state": "SCHEDULED",
        "scheduled_publish_time": ts(x["at"]), "is_ai_generated": True}}], "sync_response_to_workbench": False, "thought": "Schedule the short version on its page"})
    r = (((out.get("data") or {}).get("results") or [{}])[0]).get("response") or {}; d = r.get("data") or {}
    vid = d.get("id") or d.get("video_id") or (d.get("data") or {}).get("id")
    if not r.get("successful") or not vid:
        print("   POST FAILED", json.dumps(out)[:700], "-> old ones go back", flush=True)
        for i, v in old.items(): move(i, p, when(v))
        failed += 1; continue
    x["id"] = str(vid); json.dump(plan, open("fb_shorts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fb_calendar.add(p, ts(x["at"]), ("seerah " if p == dup_guard.PAGE else "") + n)
    if p == dup_guard.PAGE:            # Instagram gets the same clip after Facebook (ig_mirror.py)
        q = json.load(open("long/ig_queue.json")); q.append({"url": RAW + n + ".mp4", "at": ts(x["at"]), "title": x["caption"].split("\n")[0], "caption": x["caption"]})
        json.dump(q[-30:], open("long/ig_queue.json", "w"), ensure_ascii=False, indent=1)
    time.sleep(15); v = get(x["id"], p)
    print("   NEW", vid, v.get("published"), v.get("scheduled_publish_time"), v.get("length"), "caption same", (v.get("description") or "").strip() == x["caption"], "| answer", json.dumps(d)[:300], flush=True)
    subprocess.run("git add fb_shorts.json fb_calendar.json long/ig_queue.json; git commit -qm 'FB short scheduled'; git pull -q --rebase; git push -q", shell=True)
sys.exit(1 if failed else 0)
