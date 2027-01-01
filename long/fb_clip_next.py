"""Next Seerah clip for the Facebook page: writes EP, SLOT, AT, MORE to GITHUB_ENV and caption.txt (nothing to do = EP empty)."""
import datetime as dt, json, os, subprocess, sys
sys.path.insert(0, os.getcwd())
import fb_calendar
PAGE, TAGS = "1560061957181011", "#SeeratUnNabi #UrduIslamicStory #IslamicWaqiat"
done = json.load(open("long/fb_clips_done.json")); yt = json.load(open("long/youtube.json"))["episodes"]
have = subprocess.run(["gh", "release", "view", "seerah", "--json", "assets", "-q", ".assets[].name"], capture_output=True, text=True, check=True).stdout.split()
todo = []
for n in range(1, 200):
    e = f"{n:02d}"; p = f"long/ep{e}.json"
    if os.path.exists(p) and e in yt and f"ep{e}.mp4" in have:
        todo += [(e, k, c) for k, c in enumerate(json.load(open(p, encoding="utf-8")).get("fb_clips", [])) if f"{e}:{k}" not in done]
now, days = dt.datetime.now(dt.timezone.utc), []
for i in range(5):
    t = (now + dt.timedelta(days=i)).replace(hour=15, minute=0, second=0, microsecond=0)
    names = fb_calendar.names(PAGE, t.timestamp())
    if t > now + dt.timedelta(minutes=40) and len(names) < fb_calendar.MAX and not any(x.startswith("seerah") for x in names):
        days.append(t)
if not todo or not days:
    print("nothing to schedule: clips left", len(todo), "free days", len(days)); sys.exit()
import nasheed_bed
if not os.path.exists(nasheed_bed.MP3):      # 1 Jan: every clip needs the nasheed, and GitHub must not have that file
    msg = f"{len(todo)} Seerah clips wait: build them in a Claude session (fb_clip.py) and post with fb_shorts.yml. Page is empty from {days[0]:%d %b}"
    sys.exit(msg if days[0] < now + dt.timedelta(hours=40) else print(msg))
e, k, c = todo[0]
a, *b = c["caption"].split(" | ", 1)
open("caption.txt", "w", encoding="utf-8").write("\n".join([a, *b]) + f"\n\n{c['kw']}\n\n{TAGS}")
open(os.environ.get("GITHUB_ENV", "/dev/stdout"), "a").write(f"EP={e}\nSLOT={k}\nAT={days[0]:%Y-%m-%dT%H:%M:00Z}\nMORE={int(len(todo) > 1 and len(days) > 1)}\n")
