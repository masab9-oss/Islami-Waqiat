"""Agnes AI free video (agnes-video-2.5-flash, $0): bring 2 Ammi pictures to life. Pictures are read from this public repo."""
import json, os, sys, time, urllib.request, urllib.error
KEY = os.environ["AGNES_KEY"].strip()
M = "agnes-video-2.5-flash"
RAW = "https://raw.githubusercontent.com/masab9-oss/Islami-Waqiat/66fa3b1/kahani/pics/ammi1/"
H = {"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "story-pictures/1.0"}
KEEP = " Keep the same face, clothes, colours and hand-painted anime style. No talking, no new people, no text, no music."
CLIPS = [("ali", "p00.jpg", "The boy slowly looks up with worried eyes, blinks, breathes in and grips his bag strap tighter; hair and sunlight dust move gently; slow camera push in."),
         ("ammi", "p06.jpg", "The mother writes slowly in the notebook with her pencil, stops, blinks and looks softly at the page; the lamp light flickers gently; slow camera push in.")]


def call(url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=H)
    return json.loads(urllib.request.urlopen(r, timeout=120).read())


START = time.time()
os.makedirs("vid", exist_ok=True)
made = 0
for name, pic, move in CLIPS:
    t = time.time()
    vid = None
    k = 0
    while time.time() - START < 2700:      # the free queue is often full: ask every 3 minutes, 45 minutes for both clips together
        k += 1
        try:
            r = call("https://apihub.agnes-ai.com/v1/videos", {"model": M, "prompt": move + KEEP, "seconds": "5", "mode": "keyframe",
                                                               "size": "720P", "first_frame": RAW + pic})
            vid = r.get("video_id")
            print("TASK", name, r.get("status"), bool(vid), flush=True)
            break
        except urllib.error.HTTPError as e:
            print("TASK", name, e.code, e.read()[:300], flush=True)
            if e.code != 429 and e.code < 500:
                break
        except OSError as e:
            print("TASK", name, "network", e, flush=True)
        time.sleep(180)
    print("QUEUE", name, "tries", k, f"{time.time() - t:.0f}s", flush=True)
    t = time.time()
    while vid and time.time() - START < 3300:
        time.sleep(10)
        try:
            r = call(f"https://apihub.agnes-ai.com/agnesapi?video_id={vid}&model_name={M}")
        except urllib.error.HTTPError as e:
            print("POLL", name, e.code, e.read()[:200], flush=True)
            continue
        if r.get("status") == "failed":
            print("FAILED", name, str(r.get("error"))[:300], flush=True)
            break
        if r.get("status") == "completed" and r.get("url"):
            open(f"vid/{name}.mp4", "wb").write(urllib.request.urlopen(r["url"], timeout=180).read())
            print("VIDEO", name, f"{time.time() - t:.0f}s", os.path.getsize(f"vid/{name}.mp4"), flush=True)
            made += 1
            break
    time.sleep(max(0, 62 - (time.time() - t)))
sys.exit(0 if made else 1)
