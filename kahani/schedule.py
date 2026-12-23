"""Pick built kahani stories not yet on YouTube and give each the next free daily slot.

python kahani/schedule.py plan      -> prints "name run_id artifact publishAt" lines (max 3)
python kahani/schedule.py meta NAME -> writes /tmp/meta_NAME.json for yt_upload.py
python kahani/schedule.py record NAME VIDEO_ID PUBLISH_AT
Slot: 14:30 UTC (7:30 PM PKT), one story a day, after the last scheduled one.
"""
import json, os, sys
from datetime import datetime, timedelta, timezone

D = os.path.dirname(os.path.abspath(__file__))
UP = os.path.join(D, "uploaded.json")
SLOT = (14, 30)


def uploaded():
    return json.load(open(UP)) if os.path.exists(UP) else {}


def built():
    out = []
    for l in open(os.path.join(D, "done.txt")):
        p = l.split()
        if len(p) >= 2:
            out.append((p[0], p[1], p[2] if len(p) > 2 else "kahani_" + p[0]))
    return out


def plan(limit=3):
    up = uploaded()
    now = datetime.now(timezone.utc)
    last = max((datetime.fromisoformat(v["at"].replace("Z", "+00:00")) for v in up.values()), default=None)
    day = now.replace(hour=SLOT[0], minute=SLOT[1], second=0, microsecond=0)
    if day < now + timedelta(hours=1):
        day += timedelta(days=1)
    if last and last + timedelta(days=1) > day:
        day = last + timedelta(days=1)
    rows = []
    for name, run, art in built():
        if name in up or len(rows) >= limit:
            continue
        rows.append(f"{name} {run} {art} {day.strftime('%Y-%m-%dT%H:%M:00Z')}")
        day += timedelta(days=1)
    print("\n".join(rows))


def meta(name):
    m = json.load(open(os.path.join(D, "yt_meta.json"), encoding="utf-8"))
    c, s = m["_common"], m[name]
    out = {"yt_title": s["title"], "yt_description": c.get("desc_start", "") + s["desc"] + c["desc_end"], "yt_tags": s["tags"] + c["tags"]}
    json.dump(out, open(f"/tmp/meta_{name}.json", "w", encoding="utf-8"), ensure_ascii=False)


def record(name, vid, at):
    up = uploaded()
    up[name] = {"id": vid, "at": at}
    json.dump(up, open(UP, "w"), indent=1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        plan()
    elif cmd == "meta":
        meta(sys.argv[2])
    elif cmd == "record":
        record(*sys.argv[2:5])
