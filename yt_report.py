"""Roz subah ki report (Claude ke baghair): GitHub runs + Islami Waqiat YouTube videos -> Telegram text (report.txt)."""
import json, os, subprocess
from datetime import datetime, timedelta, timezone
from yt_upload import proxy


def items(*a, **k):
    r = proxy(*a, **k)
    for _ in range(8):
        if isinstance(r, dict) and "items" in r: return r["items"]
        if isinstance(r, dict) and r.get("results"): r = r["results"][0]
        elif isinstance(r, dict): r = r.get("response") or r.get("data") or r.get("data_preview") or {}
        else: break
    raise RuntimeError(json.dumps(r)[:200])

now = datetime.now(timezone.utc)
since = (now - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
L, bad = ["🌅 Roz ki report (GitHub khud)"], []

# 1) GitHub workflow runs, pichle 24 ghante
runs = json.loads(subprocess.check_output(["gh", "api", f"repos/{os.environ['GH_REPO']}/actions/runs?per_page=100&created=>{since}"]))["workflow_runs"]
cnt = {}
for r in runs:
    c = cnt.setdefault(r["name"], [0, 0])
    if r["conclusion"] == "success": c[0] += 1
    elif r["conclusion"] in ("failure", "timed_out"): c[1] += 1
for n in ["Make Video", "Make Hairat Facts Video", "Upload Seerah episode to YouTube", "Upload new Shorts to YouTube"]:
    ok, fail = cnt.get(n, [0, 0])
    L.append(f"{'❌' if fail else '✅'} {n}: {ok} theek" + (f", {fail} fail" if fail else ""))
    if fail: bad.append(n)
for n, (ok, fail) in cnt.items():
    if fail and n not in bad: L.append(f"❌ {n}: {fail} fail"); bad.append(n)

# 2) Islami Waqiat: aakhri 15 videos (language, schedule, views) ~3 quota units
try:
    ch = items("GET", "/youtube/v3/channels", params=[("part", "contentDetails", "query"), ("mine", "true", "query")])
    up = ch[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    pl = items("GET", "/youtube/v3/playlistItems", params=[("part", "contentDetails", "query"), ("playlistId", up, "query"), ("maxResults", "15", "query"), ("fields", "items(contentDetails(videoId))", "query")])
    ids = ",".join(i["contentDetails"]["videoId"] for i in pl)
    vs = items("GET", "/youtube/v3/videos", params=[("part", "snippet,status,statistics", "query"), ("id", ids, "query"),
                                                    ("fields", "items(snippet(title,publishedAt,defaultLanguage,defaultAudioLanguage),status(uploadStatus,privacyStatus,publishAt),statistics(viewCount))", "query")])
    sched, wrong, days, views = [], [], {}, 0
    for v in vs:
        s, st = v["snippet"], v["status"]
        if s.get("defaultLanguage") != "ur" or s.get("defaultAudioLanguage") != "ur": wrong.append(s["title"][:40])
        if st.get("uploadStatus") in ("failed", "rejected"): wrong.append("UPLOAD FAIL: " + s["title"][:40])
        if st.get("publishAt") and st["privacyStatus"] == "private":
            sched.append(st["publishAt"]); days[st["publishAt"][:10]] = days.get(st["publishAt"][:10], 0) + 1
        if s["publishedAt"] >= since: views += int(v.get("statistics", {}).get("viewCount", 0))
    L.append(f"📅 Islami Waqiat scheduled: {len(sched)} ({', '.join(sorted(d[5:] + ' ' + str(n) for d, n in days.items())) or 'koi nahi'})")
    many = [d for d, n in days.items() if n > 3]
    if many: L.append("❌ Ek din mein bohat videos: " + ", ".join(many)); bad.append("bunch")
    if wrong: L.append("❌ Language/upload masla: " + "; ".join(wrong)); bad.append("lang")
    else: L.append("✅ Sab videos Urdu (video + audio)")
    L.append(f"👁 Kal ki nayi videos ke views: {views}")
except Exception as e:
    L.append(f"⚠️ YouTube check nahi ho saka: {str(e)[:150]}")
    bad.append("yt")

L.append("Sab theek ✅" if not bad else "Kuch kharab hai: Claude ko ye report bhej dein.")
open("report.txt", "w").write("\n".join(L))
print("\n".join(L))
