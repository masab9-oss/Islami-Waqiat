"""Cosmic upload gate (Masab 28 Dec: "jab tak rules se pass na ho, upload na ho").

Checks the rendered Short against the locked Cosmic rules (memory: cosmic-rules.md) and exits 1 on any failure,
so space.yml never uploads it. Reasons go to spacefacts/out/qa_fail.txt for the Telegram alert.

usage: python spacefacts/remo/qa.py [video] [props] [meta]
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H = 270, 480            # frames are checked at quarter size
TEXT_ROWS = (57, 175)      # full size 230-700: the big words live here, above the planet
PLANET_ROWS = (200, 425)   # full size 800-1700: where the planet sits


def frames(video):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def text_pixels(f):
    a = f[TEXT_ROWS[0]:TEXT_ROWS[1]].astype(np.int16)
    white = a.min(2) > 190
    yellow = (a[..., 0] > 200) & (a[..., 1] > 160) & (a[..., 2] < 90)
    return int((white | yellow).sum())


def hard_edge(f):
    """A picture rectangle / letterbox shows as a row where almost the whole width jumps in brightness."""
    b = f.max(2).astype(np.int16)
    d = np.abs(np.diff(b, axis=0)) > 25
    return bool((d.mean(1) > 0.8).any())


def flash_at(props, shot, i):
    """Opacity of the approved white cut flash at frame i (same formula as Edit.tsx motion(), fx "classic")."""
    if props.get("fx") != "classic" or not shot or shot["k"] in ("chat", "pov", "hookend") or shot["s"] < props.get("drop", 0) - 1:
        return 0.0
    return 0.55 * math.exp(-(i - shot["s"]) / 3)


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower())) - {"the", "a", "of", "is", "in", "this", "here", "space", "shorts", "you", "your"}


def main():
    video = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out", "video.mp4")
    props = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "public", "props.json")))
    meta = json.load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "out", "meta.json")))
    fail = []
    if not props.get("full"):
        fail.append("not the approved full-screen punch style")
    fr = frames(video)
    n = len(fr)
    fps = props.get("fps", 30)
    if not 8 * fps <= n <= 13 * fps:
        fail.append(f"length {n / fps:.1f} s (must be 8-13 s)")
    shots = props.get("shots", [])
    if shots and shots[0]["k"] != "hook":
        fail.append("first shot is not the hook")
    hook = " ".join(shots[0].get("lines", [])) if shots else ""
    if not re.search(r"\d", hook) or ":" not in hook:
        fail.append(f"first frame needs NAME: + number, has '{hook}'")
    if any(s["k"] == "warp" for s in shots):
        fail.append("warp shot (dark empty frames)")
    starts = {s["s"] for s in shots}
    kind = {}
    for s in shots:
        for k in range(s["s"], s["s"] + s["d"]):
            kind[k] = s
    bad_text, bad_side, bad_edge = [], [], []
    for i in range(0, n, 3):
        if any(0 <= i - st < 3 for st in starts):   # words pop in on the 2nd frame of a shot
            continue
        f = fr[i]
        if text_pixels(f) < 800:
            bad_text.append(i)
        side = max(f[PLANET_ROWS[0]:PLANET_ROWS[1], :4].mean(), f[PLANET_ROWS[0]:PLANET_ROWS[1], -4:].mean())
        # 29 Dec: the white cut flash lights the whole frame and was mistaken for a cut-off planet: take it out first
        a = flash_at(props, kind.get(i), i)
        side = (side - 255 * a) / (1 - a)
        if side > 15:
            bad_side.append(i)
        if (kind.get(i) or {}).get("k") != "pov" and hard_edge(f):
            bad_edge.append(i)
    if bad_text:
        fail.append(f"no fact text on screen at {len(bad_text)} moments (first {bad_text[0] / fps:.1f} s)")
    if len(bad_side) > 2:
        fail.append(f"planet cut off at the sides (over-zoom) at {len(bad_side)} moments (first {bad_side[0] / fps:.1f} s)")
    if len(bad_edge) > 2:
        fail.append(f"black bar / picture edge at {len(bad_edge)} moments (first {bad_edge[0] / fps:.1f} s)")
    if text_pixels(fr[0]) < 3000:
        fail.append("first frame text too small or missing")
    diff = float(np.abs(fr[0].astype(np.int16) - fr[-1].astype(np.int16)).mean())
    if diff > 4:
        fail.append(f"last frame is not the first frame (diff {diff:.1f})")
    # 26/27 Dec rule: keywords in title + first 2 description lines, 2-3 hashtags
    title, desc, tags = meta.get("title", ""), meta.get("description", ""), meta.get("tags", [])
    # 2 Jan 2027: views fell to 69-410 when titles hid the planet ("The air here...", "Winter here...").
    # Title must start with the same name frame 1 shows (hook "VENUS: ..." -> title "VENUS ...").
    name_words = [w for w in re.findall(r"[a-z]+", hook.split(":")[0].lower()) if w != "the"]
    title_words = [w for w in re.findall(r"[a-z]+", title.lower()) if w != "the"]
    if name_words and title_words[:1] != name_words[:1]:
        fail.append(f"title must start with '{name_words[0].upper()}' (the frame-1 name), has '{title}'")
    tagset = {t.lower() for t in re.findall(r"#(\w+)", title + " " + desc)}
    if not 2 <= len(tagset) <= 3:
        fail.append(f"{len(tagset)} different hashtags (must be 2-3)")
    if len(tags) < 5:
        fail.append("fewer than 5 tags")
    head = " ".join(desc.split("\n")[:2]).lower()
    if not any(t.lower() in head for t in tags[:3]):
        fail.append("main keyword not in the first 2 description lines")
    # different topic every day: compare with every title that passed before
    seen_p = os.path.join(ROOT, "qa_titles.json")
    seen = json.load(open(seen_p)) if os.path.exists(seen_p) else []
    me = words(title)
    for t in seen:
        o = words(t)
        if me and o and len(me & o) / len(me | o) > 0.6:
            fail.append(f"topic too close to an earlier video: '{t}'")
            break
    if fail:
        msg = "\n".join("- " + f for f in fail)
        print("QA FAILED:\n" + msg)
        open(os.path.join(ROOT, "out", "qa_fail.txt"), "w").write(msg)
        sys.exit(1)
    json.dump(seen + [title], open(seen_p, "w"), ensure_ascii=False, indent=0)
    print(f"QA passed: {n} frames, loop diff {diff:.1f}, {len(tagset)} hashtags")


if __name__ == "__main__":
    main()
