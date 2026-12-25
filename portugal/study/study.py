"""Study (read only): best videos of reference channels: titles, length, views, thumbnails, YouTube's own preview frames -> pace of cuts."""
import io, json, os, re, subprocess, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import yt_upload as Y
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); Y.CUR[0] = "portugal"; assert Y.direct("portugal")
def g(ep, **q):
    r = Y.proxy("GET", "/youtube/v3/" + ep, params=[(k, v, "query") for k, v in q.items()]); return r["data"] if r["status"] < 300 else print(ep, r["status"], str(r["data"])[:200]) or {"items": []}
out = {}
for h in ["PortugalEsquecidoOficial", "portugalparatodos8673", "fern-tv", "johnnyharris", "ARTEde", "RealLifeLore", "visaoportugal", "nationalgeographicportugal"]:
    c = g("channels", part="snippet,statistics,contentDetails", forHandle=h)["items"] if h else []
    if not c:
        continue
    ids, tok = [], ""
    for _ in range(2):
        p = g("playlistItems", part="contentDetails", playlistId=c[0]["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50, **({"pageToken": tok} if tok else {})); ids += [i["contentDetails"]["videoId"] for i in p["items"]]; tok = p.get("nextPageToken", "")
        if not tok:
            break
    vs = []
    for k in range(0, len(ids), 50):
        vs += g("videos", part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50]))["items"]
    vs = [v for v in vs if re.search(r"PT(\d+H)?\d+M", v["contentDetails"]["duration"]) and not re.match(r"PT[12]M", v["contentDetails"]["duration"])]; vs.sort(key=lambda v: -int(v["statistics"].get("viewCount", 0)))
    out[h] = [{"id": v["id"], "t": v["snippet"]["title"], "d": v["contentDetails"]["duration"], "v": int(v["statistics"].get("viewCount", 0)), "at": v["snippet"]["publishedAt"][:10], "th": v["snippet"]["thumbnails"]["medium"]["url"], "desc": v["snippet"]["description"][:300]} for v in vs[:8]]
    print("##", h, c[0]["snippet"]["title"], c[0]["statistics"].get("subscriberCount"))
    for x in out[h]:
        print(x["v"], x["d"], x["at"], x["id"], x["t"], flush=True)
json.dump(out, open(D + "/study.json", "w"), ensure_ascii=False, indent=0)
S = Image.new("RGB", (8 * 324, 184 * len(out)))
for r, h in enumerate(out):
    for k, x in enumerate(out[h]):
        try:
            S.paste(Image.open(io.BytesIO(urllib.request.urlopen(x["th"], timeout=20).read())).convert("RGB").resize((320, 180)), (k * 324, r * 184))
        except Exception as e:
            print(e)
S.save(D + "/thumbs.jpg", quality=80)
for h in out:
    for x in out[h][:1]:
        r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "sb0", "-o", f"/tmp/{x['id']}.%(ext)s", "https://www.youtube.com/watch?v=" + x["id"]], capture_output=True, text=True); print("frames", h, x["id"], r.returncode, r.stderr[-200:], flush=True)
        j = subprocess.run(["yt-dlp", "-q", "--no-warnings", "--skip-download", "--write-auto-subs", "--sub-format", "vtt", "--sub-langs", "pt,en", "-o", f"{D}/{x['id']}", "https://www.youtube.com/watch?v=" + x["id"]], capture_output=True, text=True); print("subs", j.returncode, j.stderr[-150:])
subprocess.run(f"cp /tmp/*.mhtml {D}/ 2>/dev/null; ls -la {D}", shell=True)
