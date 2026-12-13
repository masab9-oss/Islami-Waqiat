"""Print the next Seerah episode (NN) whose every 'ai' beat has a picture in long/epNN_map.json and that has
no video yet (no epNN.mp4 / epNN_draft.mp4 in release 'seerah', not in long/youtube.json). Empty = none.
Rule (Masab): never build with a missing picture, never build an episode twice.
usage: python long/next_ready.py "<release asset names>" [skip NN ...]"""
import json, os, re, sys
rel = set(sys.argv[1].split()) if len(sys.argv) > 1 else set()
skip = set(sys.argv[2:])
yt = json.load(open("long/youtube.json")).get("episodes", {})
missing = {}
for name in sorted(os.listdir("long")):
    m = re.fullmatch(r"ep(\d\d)\.json", name)
    if not m:
        continue
    n = m.group(1)
    if n in skip or n in yt or f"ep{n}.mp4" in rel or f"ep{n}_draft.mp4" in rel:
        continue
    mp = json.load(open(f"long/ep{n}_map.json")) if os.path.exists(f"long/ep{n}_map.json") else {}
    flat = [b for sc in json.load(open(f"long/{name}"))["scenes"] for b in sc["beats"]]
    need = [i for i, b in enumerate(flat, 1) if (b.get("visual") or {}).get("type") == "ai" and str(i) not in mp]
    if not need:
        print(n)
        sys.exit(0)
    if len(need) < len(flat):
        missing[n] = need
if missing and os.environ.get("REPORT"):
    with open(os.environ["REPORT"], "w") as f:
        f.write("\n".join(f"Ep{int(n)}: {len(b)} tasveerein baaki (beats {', '.join(map(str, b))})" for n, b in missing.items()))
