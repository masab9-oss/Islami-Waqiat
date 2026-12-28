"""27 Dec (Masab): move scheduled Islamic Waqiat FB posts to Pakistan/India time. Text untouched; read back.
python fb_retime.py ID=2026-12-28T13:30:00Z ..."""
import datetime as dt, sys, time
import requests
import dup_guard
G, PAGE = dup_guard.G, "1560061957181011"
acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,access_token")
acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
tok = next(a["access_token"] for a in acc if a["id"] == PAGE)
f = "description,published,scheduled_publish_time"
bad = 0
for a in sys.argv[1:]:
    i, at = a.split("=", 1)
    ts = int(dt.datetime.fromisoformat(at.replace("Z", "+00:00")).timestamp())
    before = requests.get(G + i, params={"access_token": tok, "fields": f}, timeout=60).json()
    r = requests.post(G + i, data={"access_token": tok, "scheduled_publish_time": ts}, timeout=60).json()
    time.sleep(5)
    now = requests.get(G + i, params={"access_token": tok, "fields": f}, timeout=60).json()
    got = now.get("scheduled_publish_time", "")
    ok = got.startswith(at[:16].replace("Z", "")) and now.get("description") == before.get("description") and now.get("published") is not True
    print("RETIME", i, before.get("scheduled_publish_time"), "->", got, r, "OK" if ok else "PROBLEM")
    bad += not ok
sys.exit(1 if bad else 0)
