"""Masab 29 Dec: the old long Facebook videos stay on hold, not deleted and not public.
Every post in fb_shorts.json "old" that is still waiting and would go out within 25 days is moved to 28 days ahead (fb_hold.yml, every day),
so about 25 days of failed runs, each with a Telegram message, would have to pass before one could go public.
Only touches items whose short version is really scheduled ("id"). fb_hold.py [list]"""
import datetime as dt, json, sys, time
import requests, dup_guard
G = dup_guard.G
acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,name,access_token&limit=100")
acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
tok = {a["id"]: a["access_token"] for a in acc}
now = dt.datetime.now(dt.timezone.utc)
to = int((now + dt.timedelta(days=28)).replace(hour=15, minute=0, second=0, microsecond=0).timestamp())
get = lambda i, p: requests.get(G + i, params={"access_token": tok[p], "fields": "published,scheduled_publish_time,length,status"}, timeout=60).json()


def when(v):
    t = v.get("scheduled_publish_time")
    return None if not t else t if isinstance(t, int) else int(dt.datetime.strptime(t, "%Y-%m-%dT%H:%M:%S%z").timestamp())


bad = 0
for x in json.load(open("fb_shorts.json", encoding="utf-8")):
    p = x["page"]
    if not x.get("id"):
        continue
    if len(sys.argv) > 1:
        v = get(x["id"], p); print("NEW ", x["name"], x["id"], v.get("published"), v.get("scheduled_publish_time"), v.get("length"), (v.get("error") or {}).get("message", ""))
    for i in x["old"]:
        v = get(i, p); t = when(v)
        if v.get("error") or v.get("published") or not t:
            print("GONE" if v.get("error") else "PUBLIC", i, x["name"], (v.get("error") or {}).get("message", ""))
            bad += (v.get("error") or {}).get("code") != 100; continue        # 100 = deleted by hand
        if len(sys.argv) == 1 and t < now.timestamp() + 25 * 86400:
            r = requests.post(G + i, data={"access_token": tok[p], "scheduled_publish_time": to}, timeout=60).json(); time.sleep(4); t = when(get(i, p))
            if t != to:
                bad += 1; print("PROBLEM", i, r)
        print("HOLD", i, x["name"], dt.datetime.fromtimestamp(t, dt.timezone.utc))
if len(sys.argv) > 1:         # anything else still waiting on the pages
    known = {i for x in json.load(open("fb_shorts.json", encoding="utf-8")) for i in [x.get("id"), *x["old"]]}
    for p in sorted({x["page"] for x in json.load(open("fb_shorts.json", encoding="utf-8"))}):
        for e in ("scheduled_posts?fields=id,scheduled_publish_time,message,attachments{target{id}}", "video_reels?fields=id,description,status,scheduled_publish_time"):
            for v in requests.get(G + p + "/" + e, params={"access_token": tok[p], "limit": 100}, timeout=60).json().get("data", []):
                ids = {v["id"], v["id"].split("_")[-1], *[(a.get("target") or {}).get("id") for a in (v.get("attachments") or {}).get("data", [])]}
                if v.get("scheduled_publish_time"):
                    print("WAITING", p, "known" if ids & known else "OTHER", e.split("?")[0], ids, v["scheduled_publish_time"], (v.get("message") or v.get("description") or "")[:50].replace("\n", " "))
sys.exit(1 if bad else 0)
