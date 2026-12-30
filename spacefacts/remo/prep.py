"""Cosmic edit v5 (Remotion + real NASA pictures), Masab 21 Dec: "editing behtar karne ke liye kuch joro".
Same Sun-edit music structure as edit2 (chat lines, POV on the drop, beat cuts, info end, NCS music),
but every shot is a real NASA picture (images.nasa.gov, public domain) and the motion graphics are
rendered by Remotion (src/Edit.tsx): spring text, punch-ins, zoom blur, RGB glitch, film grain.

  python spacefacts/remo/prep.py <n> [music_url]
writes spacefacts/remo/public/{props.json, music.wav, img_*.jpg} and spacefacts/out/meta.json.
No NASA picture for a body -> our own render of that body (edit2), never a different object.
"""
import json, os, re, subprocess, sys, urllib.parse, urllib.request

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
PUB = os.path.join(HERE, "public")
sys.path.insert(0, os.path.join(DIR, "edit"))  # edit2 + variety
import edit2 as E2  # noqa: E402

FPS = 30
# search words per body: only pictures OF that object
Q = {
    "sun": ["sun solar dynamics observatory", "solar flare sun"],
    "earth": ["earth from space blue marble", "earth from orbit"],
    "moon": ["full moon", "moon surface lunar"],
    "mercury": ["mercury messenger planet"],
    "venus": ["venus planet"],
    "mars": ["mars planet globe"],
    "jupiter": ["jupiter juno", "jupiter great red spot"],
    "saturn": ["saturn cassini rings"],
    "uranus": ["uranus planet"],
    "neptune": ["neptune voyager"],
    "blackhole": ["black hole illustration", "black hole accretion disk"],
    "pulsar": ["pulsar neutron star", "magnetar"],
    "galaxy": ["spiral galaxy hubble", "andromeda galaxy"],
    "redgiant": ["betelgeuse", "red supergiant star"],
    "bluestar": ["massive star hubble", "wolf-rayet star"],
}
NEED = {  # one of these words must be in the NASA title/keywords
    "sun": ["sun", "solar"], "earth": ["earth"], "moon": ["moon", "lunar"], "mercury": ["mercury"],
    "venus": ["venus"], "mars": ["mars"], "jupiter": ["jupiter"], "saturn": ["saturn"], "uranus": ["uranus"],
    "neptune": ["neptune"], "blackhole": ["black hole"], "pulsar": ["pulsar", "neutron star", "magnetar"],
    "galaxy": ["galaxy", "andromeda"], "redgiant": ["betelgeuse", "red giant", "supergiant"],
    "bluestar": ["star", "wolf-rayet"],
}
BAD = re.compile(r"team|engineer|technician|briefing|conference|press|award|logo|chart|graph|diagram|model|"
                 r"mockup|poster|astronaut|launch|rocket|mission control|workers|student|people|scientist|"
                 r"spacecraft|instrument|telescope mirror|test|clean ?room|artist'?s? (crew|vehicle)", re.I)


def _get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": "cosmic-edit/1.0"})
    return urllib.request.urlopen(req, timeout=timeout).read()


def nasa_images(body, want=4, extra=None):
    out, seen = [], set()
    for q in ([extra] if extra else []) + Q.get(body, [body]):
        try:
            data = json.loads(_get("https://images-api.nasa.gov/search?" + urllib.parse.urlencode(
                {"q": q, "media_type": "image"})))
        except Exception as e:  # noqa: BLE001
            print("nasa search failed", q, e)
            continue
        for it in data.get("collection", {}).get("items", [])[:40]:
            d = it["data"][0]
            txt = (d.get("title", "") + " " + " ".join(d.get("keywords", []))).lower()
            if BAD.search(d.get("title", "")) or not any(w in txt for w in NEED.get(body, [body])):
                continue
            if body != "sun" and ("sun" in d.get("title", "").lower().split() and body not in txt):
                continue
            href = next((l["href"] for l in it.get("links", []) if l.get("render") == "image"), None)
            if not href or d["nasa_id"] in seen:
                continue
            seen.add(d["nasa_id"])
            out.append((d["nasa_id"], href.replace("~thumb", "~large").replace("http://", "https://")))
            if len(out) >= want:
                return out
    return out


# NASA Scientific Visualization Studio pages (public domain moving animations), checked by hand per body
SVS = {}
# direct SVS files (the SVS api page is not JSON for scripts): black hole accretion disk simulation (SVS 13326)
SVS_MP4 = {"blackhole": ["https://svs.gsfc.nasa.gov/vis/a010000/a013300/a013326/Black_Hole_Accretion_Disk_Sim_1080.mp4"]}
MOVE = re.compile(r"animation|visualization|simulation|time-?lapse|flyby|fly-?through|zoom|rotat|spin|view of", re.I)


def _svs_mp4s(pid):
    found = []

    def walk(o):
        if isinstance(o, dict):
            u = str(o.get("url", ""))
            if u.endswith(".mp4") and 600 <= int(o.get("width") or 0) <= 1920:
                found.append(u.replace("http://", "https://"))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(json.loads(_get(f"https://svs.gsfc.nasa.gov/api/{pid}")))
    return found[:2]


def nasa_videos(body, want=2):
    """Moving NASA clips of exactly this body (SVS first, then NASA video library titles that name it)."""
    urls = list(SVS_MP4.get(body, []))
    for pid in SVS.get(body, []):
        try:
            urls += _svs_mp4s(pid)
        except Exception as e:  # noqa: BLE001
            print("svs failed", pid, e)
        if len(urls) >= want:
            break
    for q in Q.get(body, [body])[:1]:
        if len(urls) >= want:
            break
        try:
            items = json.loads(_get("https://images-api.nasa.gov/search?" + urllib.parse.urlencode(
                {"q": q, "media_type": "video"}))).get("collection", {}).get("items", [])[:25]
        except Exception as e:  # noqa: BLE001
            print("nasa video search failed", e)
            items = []
        for it in items:
            t = it["data"][0].get("title", "")
            if BAD.search(t) or not MOVE.search(t) or not any(w in t.lower() for w in NEED.get(body, [body])):
                continue
            try:
                fl = json.loads(_get(it["href"], 30))
                mp4 = [f for f in fl if f.endswith("~mobile.mp4")] or [f for f in fl if f.endswith("~small.mp4")]
                if mp4:
                    urls.append(mp4[0].replace("http://", "https://"))
                    print("nasa video", body, t)
            except Exception:  # noqa: BLE001
                continue
            if len(urls) >= want:
                break
    out = []
    for i, u in enumerate(urls[:want]):
        raw = os.path.join(PUB, f"raw_{body}_{i}.mp4")
        fn = f"img_{body}_v{i}.mp4"
        try:
            subprocess.run(["curl", "-sL", "--retry", "2", "-m", "180", "-o", raw, u], check=True)
            # 5 s from ~40% into the clip: NASA clips open (and often close) with text/title cards (22 Dec sample
            # showed one), the middle is the footage. Muted, 1080 wide, constant 30 fps.
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw],
                                       capture_output=True, text=True).stdout.strip() or 0)
            st = max(3.0, min(dur * 0.4, dur - 6)) if dur > 9 else 0.0
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{st:.2f}", "-i", raw, "-t", "5", "-an", "-vf",
                            "scale=1080:-2,fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                            "-pix_fmt", "yuv420p", os.path.join(PUB, fn)], check=True)
            out.append(fn)
            print("video", body, u)
        except Exception as e:  # noqa: BLE001
            print("video failed", u, e)
        if os.path.exists(raw):
            os.remove(raw)
    return out


def fetch(body, k, edit):
    """-> list of local file names (public/) for this body: moving clips first, then pictures."""
    # 28 Dec Masab: the WHOLE planet/star must be on screen. NASA pictures are often close-ups or cut-off disks,
    # so the full-screen punch edits use only our own whole-disk render (plus the 3D shots).
    files = [] if edit.get("punch") else nasa_videos(body)
    for i, (nid, url) in enumerate([] if edit.get("punch") else nasa_images(body, 4, (edit.get("nasa") or {}).get(body))):
        fn = f"img_{body}_{i}.jpg"
        try:
            raw = None
            for u in (url, url.replace("~large", "~medium"), url.replace("~large", "~orig")):
                try:
                    raw = _get(u, 60)
                    break
                except Exception as e:  # noqa: BLE001
                    print("nasa try failed", u, e)
            if raw is None:
                continue
            p = os.path.join(PUB, fn)
            open(p, "wb").write(raw)
            im = Image.open(p).convert("RGB")
            if min(im.size) < 500:
                continue
            im.thumbnail((1600, 1600))
            im.save(p, quality=90)
            files.append(fn)
            print("nasa", body, nid, im.size)
            if len(files) >= 5:
                break
        except Exception as e:  # noqa: BLE001
            print("nasa download failed", nid, e)
    if not files or all(f.endswith(".mp4") for f in files):   # own render of exactly this body
        img = np.zeros((E2.H, E2.W, 3), np.float32)   # renderers expect the full frame
        E2.draw_body(img, body, E2.W // 2, E2.H // 2, 380, 1.0)
        img = img[E2.H // 2 - 540:E2.H // 2 + 540]
        if edit.get("punch") and (body == "sun" or body in E2.SPECIAL):
            # 29 Dec: the glow / beams / arms must end before the screen edge (picture is shown at up to ~1.25x),
            # otherwise the square edge of the picture shows and the object looks cut off
            r0 = {"sun": 384, "redgiant": 346, "bluestar": 346, "galaxy": 280, "blackhole": 300, "pulsar": 200}.get(body, 300)
            yy, xx = np.mgrid[0:1080, 0:E2.W]
            k = np.clip((425 - np.hypot(xx - E2.W // 2, yy - 540)) / (425 - r0), 0, 1)
            img = img * (k * k * (3 - 2 * k))[..., None]
        fn = f"img_{body}_own.jpg"
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(PUB, fn), quality=92)
        files = files + [fn]
        print("own render", body)
    return files


HAS_3D = ["sun", "earth", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "blackhole"]


def copy_tex():
    import shutil
    for b in HAS_3D:
        src = os.path.join(DIR, "edit", "tex", b + ".jpg")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(PUB, f"tex_{b}.jpg"))


def plan_punch(edit, period):
    """28 Dec (Masab: keep the approved 3D editing; Muse review: full screen, huge text, big easy number on frame 1,
    hard names later, ~12 s, question at the end, no subscribe card). Same beat-cut montage as the approved edits."""
    main = edit["main"][0]
    seq, t = [(0.0, 1.5, "hook", (main, edit["hook"]))], 1.5
    for body, who, line in edit["chat"]:
        seq.append((t, 1.2, "chat", (body, who, line)))
        t += 1.2
    drop = t
    seq.append((t, 0.8, "pov", tuple(edit["pov"])))
    t += 0.8
    cut = period
    while cut < 0.45:
        cut *= 2
    rel = [b for b in dict.fromkeys(c[0] for c in edit["chat"]) if b != main]
    mont = [("zoom", (main,)), ("close", (main,)), ("spin", (main,))]
    if main not in E2.SPECIAL and rel and rel[0] not in E2.SPECIAL:
        mont.insert(1, ("pair", (main, rel[0])))
    mont += [("close", (main,)), ("zoom", (main,)), ("spin", (main,))]   # no warp: dark star frame read as black (Muse 28 Dec)
    end = t + 2.6
    k = 0
    while t + cut <= end + 0.05 and k < len(mont):
        seq.append((t, cut, mont[k][0], mont[k][1]))
        t += cut
        k += 1
    seq.append((t, 2.0, "info", (main, edit["info"])))
    t += 2.0
    seq.append((t, 1.2, "q", (main, edit["q"])))
    t += 1.2
    # 28 Dec Muse check: the last frame is the first frame again (same picture, same words) = clean loop
    seq.append((t, 0.5, "hookend", (main, edit["hook"])))
    t += 0.5
    return seq, drop, t


def main():
    edits = json.load(open(os.path.join(DIR, "edits2.json")))
    if sys.argv[1] == "punch":   # 28 Dec: the new full-screen 3D edits first, in order
        used_p = os.path.join(DIR, "edits_used.json")
        used = json.load(open(used_p)) if os.path.exists(used_p) else []
        left = sorted([x for x in edits if x.get("punch") and x["n"] not in used], key=lambda x: x["n"])
        if not left:
            print("no punch edit left")
            sys.exit(3)
        edit = left[0]
        json.dump(used + [edit["n"]], open(used_p, "w"))
        n = edit["n"]
    elif sys.argv[1] in ("next", "series"):
        # next: daily Short (Masab 22 Dec: "jo karna hai karo, behtar se behtar"): next unused edits2
        # series: Masab 23 Dec, one of the 3 daily Shorts is a numbered series part ("Ranking the scariest
        # things in space"), in part order; every part also works alone
        used_p = os.path.join(DIR, "edits_used.json")
        used = json.load(open(used_p)) if os.path.exists(used_p) else []
        import variety
        if sys.argv[1] == "series":
            left = sorted([x for x in edits if x.get("series") and x["n"] not in used], key=lambda x: x["part"])
            edit = left[0] if left else None
        else:
            edit = variety.choose([x for x in edits if x["n"] not in used and not x.get("series") and not x.get("punch")])
        if edit is None:
            sys.exit("no unused edit left: add new edits to spacefacts/edits2.json")
        json.dump(used + [edit["n"]], open(used_p, "w"))
        variety.record(edit)
        n = edit["n"]
    else:
        n = int(sys.argv[1])
        edit = next(x for x in edits if x["n"] == n)
    os.makedirs(PUB, exist_ok=True)
    os.makedirs(E2.OUT, exist_ok=True)
    for f in os.listdir(PUB):
        if f.startswith(("img_", "tex_")) or f in ("props.json", "music.wav"):
            os.remove(os.path.join(PUB, f))
    music, credit = (sys.argv[2] if len(sys.argv) > 2 else ""), os.environ.get("MUSIC_CREDIT", "")
    if not music:
        ms = json.load(open(os.path.join(DIR, "edit", "music.json")))
        pick = ms[n % len(ms)]
        music, credit = pick["url"], credit or pick["credit"]
    local = os.path.join(E2.OUT, "track.mp3")
    if music.startswith("http"):
        subprocess.run(["curl", "-sL", "--retry", "3", "-o", local, music], check=True)
    else:
        local = music
    drop_m, period = E2.analyse(local)
    seq, drop_v, total = plan_punch(edit, period) if edit.get("punch") else E2.plan(edit, period)
    off = drop_m - drop_v
    pre = max(0.0, -off)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0.0, off):.3f}", "-i", local, "-t", f"{total:.3f}",
                    "-af", f"adelay={int(pre * 1000)}|{int(pre * 1000)},afade=t=out:st={total - 0.25:.2f}:d=0.25,"
                    "loudnorm=I=-12:TP=-1", "-ar", "44100", "-ac", "2", os.path.join(PUB, "music.wav")], check=True)
    bodies = []
    for s, d, k, a in seq:
        if k in ("chat", "hook", "q", "hookend"):
            bodies.append(a[0])
        elif k in ("pov", ):
            bodies.append(a[2])
        elif k in ("zoom", "spin", "close", "stage", "info"):
            bodies.append(a[0])
        elif k in ("pair", "grid"):
            bodies += list(a[0]) if k == "grid" else list(a)
    copy_tex()
    imgs = {b: fetch(b, i, edit) for i, b in enumerate(dict.fromkeys(bodies))}
    use = {b: 0 for b in imgs}

    def pick(b):   # a different picture of the same body on every cut
        f = imgs[b][use[b] % len(imgs[b])]
        use[b] += 1
        return f
    # deep-space bodies are named as the chat names them (galaxy = "Andromeda", not always "Milky Way")
    NM = dict(E2.NAMES)
    for b, who, _ in edit.get("chat", []):
        if b in E2.SPECIAL and who.strip(": "):
            NM[b] = who.strip(": ").upper()
    shots = []
    for s, d, k, a in seq:
        sh = {"s": round(s * FPS), "d": max(1, round(d * FPS)), "k": k}
        if k in ("hook", "hookend"):
            sh.update(img=imgs[a[0]][0], lines=a[1])
            # 30 Dec Masab card: question opening on the strongest whole-planet 3D shot (5-video test)
            if edit.get("hook3d") and a[0] in HAS_3D and not os.environ.get("NO_3D"):
                sh["td"] = a[0]
        elif k == "q":   # same picture as the first frame, so the end runs into the start again
            sh.update(img=imgs[a[0]][0], lines=a[1])
        elif k == "chat" and edit.get("punch"):
            sh.update(img=pick(a[0]), who=a[1], l1=a[2])
            if a[0] in HAS_3D and not os.environ.get("NO_3D"):
                sh["td"] = a[0]
        elif k == "chat":
            sh.update(img=pick(a[0]), l1=a[1], l2=a[2])
        elif k == "pov" and edit.get("punch"):
            sh.update(img=pick(a[2]), l1=a[1])
        elif k == "pov":
            sh.update(img=pick(a[2]), l1=a[0], l2=a[1])
        elif k == "stage":
            sh.update(img=pick(a[0]), stage=a[1] + 1, title=a[2], sub=a[3], name=NM.get(a[0], ""))
        elif k == "info":
            sh.update(img=pick(a[0]), lines=a[1])
        elif k == "pair":
            sh.update(img=pick(a[0]), img2=pick(a[1]), name=NM[a[0]], name2=NM[a[1]])
        elif k == "warp":
            sh.update(img=pick(bodies[0]))
        else:
            sh.update(img=pick(a[0]), name=NM.get(a[0], ""))
            # Masab 22 Dec: real 3D (Remotion Three) for the fly-in / orbit shots of bodies we can model
            if k in ("zoom", "spin") and a[0] in HAS_3D and not os.environ.get("NO_3D"):
                sh["td"] = a[0]
        if edit.get("punch") and k in ("zoom", "close", "spin", "pair", "warp"):
            # 28 Dec Masab: never an empty moment, the fact stays on screen while the planet moves
            sh["lines"] = edit["info"][:2]
        shots.append(sh)
    if edit.get("series"):   # big "PART N" badge + the end card points to the next part
        for sh in shots:
            sh["part"] = edit["part"]
    props = {"fps": FPS, "dur": round(total * FPS), "drop": round(drop_v * FPS), "beat": period * FPS,
             "fx": edit.get("fx", "classic"), "bar": list(edit["pov"][:2]), "shots": shots,
             "part": edit.get("part", 0), "full": bool(edit.get("punch"))}
    json.dump(props, open(os.path.join(PUB, "props.json"), "w"), ensure_ascii=False, indent=1)
    m = E2.meta(edit)
    m["description"] = m["description"].replace("Planet textures: Solar System Scope (CC BY 4.0).",
                                                "Images: NASA (images.nasa.gov, public domain). 3D planet textures: Solar System Scope (CC BY 4.0).")
    if edit.get("punch"):   # 26 Dec rule: search phrase in title + first 2 lines, real tags, 2-3 hashtags
        m["description"] = (edit["desc"] + "\n\nComment your answer below 👇\n\nSource: NASA, " + edit["source"]
                            + "\nImages: NASA (public domain). 3D planet textures: Solar System Scope (CC BY 4.0).\n\n#space #astronomy #shorts")
        m["tags"] = list(dict.fromkeys(edit["tags"] + ["space facts", "planets", "solar system", "astronomy", "universe", "shorts"]))[:18]
    if credit:
        m["description"] += "\n\nMusic: " + credit + "\nMusic provided by NoCopyrightSounds"
    json.dump(m, open(os.path.join(E2.OUT, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("props:", len(shots), "shots,", round(total, 1), "s,", {b: len(v) for b, v in imgs.items()})


if __name__ == "__main__":
    main()
