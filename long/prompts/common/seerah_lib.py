"""Shared helpers for Seerah prompt makers (Ep14+). Same style/rules as make_ep13.py.
usage in make_epNN.py: from seerah_lib import *; ...scene()/b()...; write(NN, TITLE, DESC, TAGS, MDHEAD, extra)
Writes epNN-prompts/epNN.json, epNN_image_prompts.md, epNN_prompts.html."""
import json, os

STYLE = ("Hand-drawn graphic novel illustration, fine ink line art with dense cross-hatching, "
         "muted palette of sand, warm brown and faded teal, matte textured paper grain, "
         "shallow depth of field, soft cinematic light, 6th-century Arabia, historically accurate, "
         "no text, no letters, no watermark.")
FACE = ("Every person's face is fully wrapped in cloth, only a thin glowing white line where the eyes are, "
        "no facial features visible.")
LIGHT = "The white light has no shape, no figure, no child, no person inside it."
KAABA = ("the Kaaba as it was in the 6th century: a plain solid cube with a completely flat top and four flat walls, "
         "fully draped in plain black cloth, one small plain wooden door set high in one wall, no arches, no domes, "
         "no minarets, no modern mosque")

# kinds: a = scene only, p = people (face line), l = holy light (light line), pl = people + light,
#        map = map beat (places, route), card = Quran card
S = []

def scene(chapter=None, quran=None):
    s = {"beats": []}
    if chapter: s["chapter"] = chapter
    if quran: s["quran"] = quran
    S.append(s)

def b(text, kind, desc, need="", **extra):
    S[-1]["beats"].append(dict(text=text, kind=kind, desc=desc, need=need, **extra))

def full_prompt(bt):
    k = bt["kind"]
    p = "16:9 wide landscape image. " + bt["desc"] + " " + STYLE
    if "p" in k: p += " " + FACE
    if "l" in k and k != "a": p += " " + LIGHT
    return p

MAPNOTE = "Map beat: sirf background map. Naam aur route Claude video mein khud lagayega."
CARDNOTE = "Quran card: sirf background. Arabic aayat aur tarjuma Claude khud likhega."

def write(num, title, desc, tags, mdhead, extra=None):
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", f"ep{num:02d}-prompts")
    os.makedirs(here, exist_ok=True)
    ep = {"title": title, "description": desc, "tags": tags, "scenes": []}
    ep.update(extra or {})
    md = ["# " + mdhead + ": image prompts\n",
          "Har prompt ka box copy karo, Google Flow (ya Gemini) mein paste karo. Image ka naam beat number rakhna (e.g. 5.3) jab bot ko bhejo.\n"]
    data = []; n = 0; words = 0
    for si, s in enumerate(S, 1):
        out = {k: v for k, v in s.items() if k != "beats"}; out["beats"] = []
        for bi, bt in enumerate(s["beats"], 1):
            n += 1; words += len(bt["text"].split()); k = bt["kind"]
            if k == "map":
                vis = {"type": "map", "places": bt["places"], "route": bt["route"], "bg_prompt": bt["desc"]}
            elif k == "card":
                vis = {"type": "card", "bg_prompt": bt["desc"]}
            else:
                vis = {"type": "ai", "prompt": bt["desc"], "need": bt["need"]}
            out["beats"].append({"text": bt["text"], "visual": vis})
            note = MAPNOTE if k == "map" else CARDNOTE if k == "card" else ""
            md.append(f"## {n}. Beat {si}.{bi}\n{bt['text']}\n")
            if note: md.append("> " + note + "\n")
            md.append("```\n" + full_prompt(bt) + "\n```\n")
            d = {"id": f"{si}.{bi}", "n": n, "ch": s.get("chapter", "") if bi == 1 else "", "ur": bt["text"], "img": full_prompt(bt)}
            if note: d["note"] = note
            data.append(d)
        ep["scenes"].append(out)
    base = os.path.join(here, f"ep{num:02d}")
    json.dump(ep, open(base + ".json", "w"), ensure_ascii=False, indent=1)
    open(base + "_image_prompts.md", "w").write("\n".join(md))
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts_template.html")).read()
    page = (tpl.replace("@@TITLE@@", mdhead).replace("@@N@@", str(n)).replace("@@KEY@@", f"ep{num}done")
            .replace("@@DATA@@", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    open(base + "_prompts.html", "w").write(page)
    print(f"Ep{num}: beats {n}, words {words}")
