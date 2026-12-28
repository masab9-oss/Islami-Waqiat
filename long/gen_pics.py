"""Make every missing Seerah picture automatically, one per beat, from that beat's own prompt.

    python long/gen_pics.py 10                  # real: fill long/ep10_map.json for beats that have no picture
    python long/gen_pics.py 07 --beats 1,5,9 --test   # test: writes nothing to the map

The picture is made FROM the beat's prompt, so it belongs to that beat: no guessing which picture goes where.
A picture is placed only if it passes all 4 checks:
  1. file check   : real image, wide 16:9, not blank/too dark/too bright, not a copy of another beat's picture
  2. adab check   : no visible face, no text/watermark, nothing modern, no cross/statue, light has no figure
  3. blind test   : a vision AI sees the picture and 4 beat descriptions (shuffled) and must pick this beat
  4. second AI    : a different vision AI must also say it shows the beat and nothing forbidden
Any failure -> the picture is made again (max TRIES). A beat that still fails is listed, never placed.
Free services: Cloudflare Workers AI (FLUX pictures + vision checkers), Hugging Face FLUX space as backup.
"""
import base64, io, json, os, random, re, sys, time, urllib.parse, urllib.request, urllib.error, uuid

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
TRIES = int(os.environ.get("GEN_TRIES", "2"))   # Masab 23 Dec: fewer rejected remakes, they waste the free limit
A = os.environ.get("CF_ACCOUNT_ID", "").strip(); T = os.environ.get("CF_TOKEN", "").strip()
CF = f"https://api.cloudflare.com/client/v4/accounts/{A}/ai/run/"
GEN_MODELS = ["@cf/black-forest-labs/flux-1-schnell", "@cf/black-forest-labs/flux-2-klein-4b"]   # cheap first (klein-9b ate ~1364 neurons a picture)
# two different families so check 4 is a real second opinion
EYE_A = ["@cf/meta/llama-4-scout-17b-16e-instruct", "@cf/mistralai/mistral-small-3.1-24b-instruct"]
EYE_B = ["@cf/mistralai/mistral-small-3.1-24b-instruct", "@cf/meta/llama-3.2-11b-vision-instruct"]
DEAD = set()
STYLE_REF = "library/clips/20261210_AQADqRJrG3jO2VB-.jpg"   # Ep8 beat 12 (no odd person in it: references leak content)
STATS = {"made": 0, "checks": 0}


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------ prompts (same text Masab pasted into Flow)
# 24 Dec test (branch agnes-test, judged by eye): klein-4b without references + "glare through an opening" wording drew the
# light best; positive words only (naming "head/ball" made models draw them).
ORB = ("a brilliant soft white glare of holy light pouring in through an opening and spilling low over the ground, "
       "its misty edges dissolving into the air")
LIGHT_RULE = (" The glare is only light and mist, and the space inside the light is empty. Any person stands at the far side of the frame, well away from the light, in a dark brown or teal cloak,"
              " and there are only the people named in this description.")
NO_LIGHT = " Natural light only, from the sky, lamps or fires. Only low flat-roofed mud houses, no towers."
EMPTY = (" The whole scene is completely empty of people: no person, no figure, no silhouette, no rider, no animal handler anywhere,"
         " only the place itself.")
SIDE = (" The glare fills only the left third of the frame; everyone stands on the right side in shadow, facing it, never inside it.")
RULES = (" No person in the picture wears all-white clothes: everyone wears brown, grey, dark or coloured cloaks."
         " Every person's head, hair and face are fully wrapped in cloth: no hair visible, no face visible."
         " No text, no letters, no writing, no signature, no watermark anywhere."
         " Hand-drawn graphic novel illustration, fine black ink line art with dense cross-hatching on every surface,"
         " muted palette of sand, warm brown and faded teal, paper grain.")


def strong(p, lit):
    """Masab 23 Dec: Agnes drew the light as a person, a white-robed man from behind and visible hair. Say it so plainly
    that the wrong picture is not made at all (every rejected picture wastes the free limit)."""
    p = re.sub(r"\ba soft pure white light\b", ORB, p, flags=re.I)
    p = re.sub(r" ?The white light has no shape[^.]*\.", "", p)
    p = re.sub(r"\bsimple white cloak\b", "simple grey-brown cloak", p, flags=re.I)
    if re.search(r"\bno (people|person|figures?)\b", p, re.I):     # 28 Dec: the people RULES made models ADD people to empty scenes
        return p + (LIGHT_RULE if lit else NO_LIGHT).split(" Any person")[0] + EMPTY + RULES.split(" No text")[1].join([" No text", ""])
    return p + (LIGHT_RULE if lit else NO_LIGHT) + (SIDE if lit else "") + RULES


def beats_of(ep):
    d = json.load(open(os.path.join(HERE, f"ep{ep}.json"), encoding="utf-8"))
    beats = [b for s in d["scenes"] for b in s["beats"]]
    md = os.path.join(HERE, "prompts", f"ep{ep}-prompts", f"ep{ep}_image_prompts.md")
    full = {}
    if os.path.exists(md):
        for m in re.finditer(r"^## (\d+)\. .*?```\n(.*?)\n```", open(md, encoding="utf-8").read(), re.S | re.M):
            full[int(m.group(1))] = m.group(2).strip()
    out = []
    for i, b in enumerate(beats, 1):
        v = b.get("visual", {})
        p = full.get(i) or ("16:9 wide landscape image. " + v.get("prompt", "") + " Hand-drawn graphic novel illustration, "
             "fine ink line art with dense cross-hatching, muted palette of sand, warm brown and faded teal, matte textured "
             "paper grain, soft cinematic light, 6th-century Arabia, historically accurate, no text, no letters, no watermark.")
        p = strong(p, "white light" in v.get("prompt", "").lower())
        out.append({"n": i, "text": b["text"], "type": v.get("type"), "need": v.get("need") or v.get("prompt", "")[:80],
                    "scene": v.get("prompt", ""), "prompt": p})
    return out


# ------------------------------------------------------------------ Cloudflare
def cf(model, payload=None, multipart=None, timeout=180):
    if multipart:
        b = uuid.uuid4().hex; body = b""
        for k, v in multipart.items():
            body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        body += f"--{b}--\r\n".encode(); ct = f"multipart/form-data; boundary={b}"
    else:
        body = json.dumps(payload).encode(); ct = "application/json"
    req = urllib.request.Request(CF + model, data=body, headers={"Authorization": f"Bearer {T}", "Content-Type": ct})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())["result"]


AGNES = os.environ.get("AGNES_KEY", "").strip()


def agnes(prompt):
    """Agnes AI (free trial price, no card): first choice when AGNES_KEY is set."""
    from PIL import Image
    body = {"model": "agnes-image-2.5-flash", "prompt": prompt[:2000], "size": "1K", "ratio": "16:9", "return_base64": True}
    ref = os.path.join(ROOT, STYLE_REF)
    if os.environ.get("AGNES_REF") == "1" and os.path.exists(ref):   # OFF: the reference (men seated in a room) leaked into most Ep17 pictures. 24 Dec test: one old Seerah picture as style reference stopped faces/white robes
        body.pop("return_base64")
        body["prompt"] = prompt[:1800] + " Use the reference picture only for the drawing style; draw a completely new scene."
        body["extra_body"] = {"image": ["data:image/jpeg;base64," + base64.b64encode(open(ref, "rb").read()).decode()],
                              "response_format": "b64_json"}
    for _ in range(3):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request("https://apihub.agnes-ai.com/v1/images/generations",
                data=json.dumps(body).encode(), headers={"Authorization": "Bearer " + AGNES, "Content-Type": "application/json",
                "User-Agent": "story-pictures/1.0"}), timeout=360).read())
            d = r["data"][0]
            raw = base64.b64decode(d["b64_json"].split(",")[-1]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=120).read()
            b = io.BytesIO(); Image.open(io.BytesIO(raw)).convert("RGB").save(b, "JPEG", quality=93)
            STATS["made"] += 1; time.sleep(4)
            return b.getvalue()
        except urllib.error.HTTPError as e:
            log("   gen agnes", e.code, e.read()[:200])
            if e.code in (400, 401, 403, 404):
                DEAD.add("agnes"); return None
            time.sleep(60)
        except Exception as e:  # noqa: BLE001
            log("   gen agnes", str(e)[:150]); time.sleep(20)
    return None


def hf_klein(prompt):
    """FLUX.2 klein-4B on its makers' own Hugging Face Space: the same model as on Cloudflare, but with a separate daily limit
    (24 Dec test: 3 of 3, 3 s each). None = limit used up or Space down."""
    if "hf-klein" in DEAD:
        return None
    try:
        from gradio_client import Client
        from PIL import Image
        o = Client("black-forest-labs/FLUX.2-klein-4B", token=os.environ.get("HF_TOKEN", "").strip() or None, verbose=False).predict(
            prompt=prompt[:2000], input_images=[], mode_choice="Distilled (4 steps)", seed=0, randomize_seed=True, width=1024, height=576,
            num_inference_steps=4, guidance_scale=1.0, prompt_upsampling=False, api_name="/infer")
        p = o[0] if isinstance(o, (list, tuple)) else o
        p = p["path"] if isinstance(p, dict) else p
        b = io.BytesIO(); Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS).save(b, "JPEG", quality=93)
        STATS["made"] += 1
        return b.getvalue()
    except Exception as e:  # noqa: BLE001
        log("   gen hf-klein", str(e)[:200]); DEAD.add("hf-klein")
        return None


def make_picture(prompt, no_agnes=False, lit=False):
    # Masab 24 Dec 15:27: Agnes spoils the pictures; make ALL beats with FLUX.2 klein (its own HF Space first, then
    # Cloudflare). Agnes is only a last resort for beats without the Prophet's light, never for light beats.
    jpg = hf_klein(prompt)
    if jpg:
        return jpg, "hf-flux-2-klein-4b"
    for model in ["@cf/black-forest-labs/flux-2-klein-4b"] + [m for m in GEN_MODELS if "klein" not in m]:
        if model in DEAD:
            continue
        try:
            if "flux-1" in model:
                r = cf(model, {"prompt": prompt[:2000], "steps": 8})
            else:
                r = cf(model, multipart={"prompt": prompt[:2000], "width": "1280", "height": "720"})
            STATS["made"] += 1
            return base64.b64decode(r["image"]), model
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:200]; log("   gen", model, e.code, msg)
            if e.code in (400, 403, 404) or "allocation" in msg or "quota" in msg.lower():
                DEAD.add(model)
        except Exception as e:  # noqa: BLE001
            log("   gen", model, str(e)[:150])
    if lit:
        return None, None   # no other maker for the Prophet's light: wait until one of the two FLUX.2 klein limits is back
    if AGNES and "agnes" not in DEAD and not no_agnes:
        jpg = agnes(prompt)
        if jpg:
            return jpg, "agnes-image-2.5-flash"
    if "pollinations" not in DEAD:  # backup 1: Pollinations (free, no key)

        for _ in range(10):
            try:
                u = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt[:1500]) +
                     f"?width=1280&height=720&model=flux&nologo=true&private=true&seed={random.randint(1, 10**6)}")
                jpg = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "islami-waqiat-bot"}), timeout=240).read()
                if jpg[:3] == b"\xff\xd8\xff" or jpg[:4] == b"\x89PNG":
                    from PIL import Image
                    b = io.BytesIO(); Image.open(io.BytesIO(jpg)).convert("RGB").save(b, "JPEG", quality=93)
                    STATS["made"] += 1; time.sleep(46)   # free limit: 1 picture / 45 s
                    return b.getvalue(), "pollinations-flux"
                log("   gen pollinations: not an image", jpg[:80])
            except urllib.error.HTTPError as e:
                log("   gen pollinations", e.code, e.read()[:120]); time.sleep(60)
            except Exception as e:  # noqa: BLE001
                log("   gen pollinations", str(e)[:120]); time.sleep(30)
        DEAD.add("pollinations")
    try:  # backup 2: Hugging Face FLUX space
        from gradio_client import Client
        from PIL import Image
        o = Client("black-forest-labs/FLUX.1-schnell", token=os.environ.get("HF_TOKEN", "").strip() or None).predict(
            prompt=prompt[:1500], width=1280, height=720, num_inference_steps=4, api_name="/infer")
        p = o[0] if isinstance(o, (list, tuple)) else o
        b = io.BytesIO(); Image.open(p).convert("RGB").save(b, "JPEG", quality=93)
        STATS["made"] += 1
        return b.getvalue(), "hf-flux-schnell"
    except Exception as e:  # noqa: BLE001
        log("   gen hf", str(e)[:150])
    return None, None


def small(jpg):
    from PIL import Image
    im = Image.open(io.BytesIO(jpg)).convert("RGB"); im.thumbnail((768, 768))
    b = io.BytesIO(); im.save(b, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def pollinations_eye(jpg, question):
    if "pol-eye" in DEAD:
        return None
    body = {"model": "openai", "temperature": 0, "messages": [{"role": "user", "content": [
        {"type": "text", "text": question + "\nAnswer with JSON only, no other words."},
        {"type": "image_url", "image_url": {"url": small(jpg)}}]}]}
    for _ in range(3):
        try:
            req = urllib.request.Request("https://text.pollinations.ai/openai", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "User-Agent": "islami-waqiat-bot"})
            out = json.loads(urllib.request.urlopen(req, timeout=120).read())
            txt = out["choices"][0]["message"]["content"]
            STATS["checks"] += 1
            return json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
        except Exception as e:  # noqa: BLE001
            log("   eye pollinations", str(e)[:120]); time.sleep(15)
    DEAD.add("pol-eye")
    return None


def ask_eye(models, jpg, question):
    """Ask a vision model; returns parsed JSON or None. Never treats 'no answer' as a pass."""
    url = small(jpg)
    for model in models:
        if model in DEAD:
            continue
        for _ in range(2):
            try:
                r = cf(model, {"messages": [{"role": "user", "content": [
                    {"type": "text", "text": question + "\nAnswer with JSON only, no other words."},
                    {"type": "image_url", "image_url": {"url": url}}]}], "max_tokens": 300, "temperature": 0}, timeout=120)
                txt = r.get("response") if isinstance(r, dict) else r
                if isinstance(txt, dict):
                    STATS["checks"] += 1; return txt
                m = re.search(r"\{.*\}", str(txt), re.S)
                if m:
                    STATS["checks"] += 1; return json.loads(m.group(0))
                log("   eye", model, "no JSON:", str(txt)[:120])
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="replace")[:200]; log("   eye", model, e.code, msg)
                if e.code in (400, 403, 404) or "allocation" in msg:
                    DEAD.add(model); break
            except Exception as e:  # noqa: BLE001
                log("   eye", model, str(e)[:120])
            time.sleep(3)
    if models is EYE_A:   # keep the two checkers different families even on backups
        return gemini_eye(jpg, question) or pollinations_eye(jpg, question)
    return pollinations_eye(jpg, question) or gemini_eye(jpg, question)


def gemini_eye(jpg, question):
    """Backup checker when Cloudflare's free daily limit is used up."""
    keys = [k for k in (os.environ.get("GEMINI_EYE_KEY", "").strip(), os.environ.get("GEMINI_EYE_KEY_2", "").strip()) if k]
    data = url_b64 = small(jpg).split(",", 1)[1]
    for key in keys:
        for model in ["gemini-flash-lite-latest", "gemini-flash-latest"]:
            if (key[-6:] + model) in DEAD:
                continue
            body = {"contents": [{"parts": [{"text": question + "\nAnswer with JSON only."},
                                            {"inline_data": {"mime_type": "image/jpeg", "data": data}}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
            try:
                req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
                out = json.loads(urllib.request.urlopen(req, timeout=90).read())
                txt = "".join(x.get("text", "") for x in out["candidates"][0]["content"]["parts"] if not x.get("thought"))
                STATS["checks"] += 1
                return json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
            except urllib.error.HTTPError as e:
                log("   eye gemini", model, e.code)
                if e.code in (429, 403, 404):
                    DEAD.add(key[-6:] + model)
            except Exception as e:  # noqa: BLE001
                log("   eye gemini", model, str(e)[:100])
    return None


# ------------------------------------------------------------------ the 4 checks
def dhash(jpg):
    from PIL import Image
    im = Image.open(io.BytesIO(jpg)).convert("L").resize((9, 8))
    px = list(im.getdata())
    return sum(1 << i for i in range(64) if px[(i // 8) * 9 + i % 8] > px[(i // 8) * 9 + i % 8 + 1])


def check1_file(jpg, others):
    from PIL import Image, ImageStat
    try:
        im = Image.open(io.BytesIO(jpg)).convert("RGB")
    except Exception:  # noqa: BLE001
        return False, "not an image"
    w, h = im.size
    if w < 1000 or not 1.6 < w / h < 1.9:
        return False, f"size {w}x{h} not wide 16:9"
    st = ImageStat.Stat(im.convert("L"))
    if st.stddev[0] < 18:
        return False, "blank/flat picture"
    if not 12 < st.mean[0] < 235:
        return False, f"too dark/bright ({st.mean[0]:.0f})"
    h0 = dhash(jpg)
    for n, hx in others.items():
        if bin(h0 ^ hx).count("1") <= 5:
            return False, f"copy of beat {n}'s picture"
    return True, "ok"


ADAB_Q = ("You check a picture for an Islamic history video about the Prophet's time. Look carefully.\n"
          "face: is any human facial feature visible (eyes, nose or mouth of any person, even small or drawn)? A face fully "
          "covered by cloth, in solid black shadow, seen from behind, or too far to see features is NOT visible.\n"
          "figure_in_light: is there any human/angel figure, wings or face inside a glow or light?\n"
          "hair: is any person's hair visible (head not fully wrapped in cloth)?\n"
          "white_robed: is any person dressed fully in white or very light robes (could be mistaken for the Prophet)?\n"
          "text: any letters, writing, numbers, logo or watermark?\n"
          "modern: anything modern (cars, machines, electric lights, power lines, glass buildings, modern clothes, plastic)?\n"
          "haram: crosses, statues worshipped in the open as the main subject, alcohol, immodest clothing?\n"
          '{"face": true/false, "hair": true/false, "white_robed": true/false, "figure_in_light": true/false, "text": true/false, "modern": true/false, "haram": true/false, '
          '"seen": "<8-12 words: what the picture shows>"}')


def check2_adab(jpg, beat):
    r = ask_eye(EYE_A, jpg, ADAB_Q)
    if r is None:
        return False, "checker gave no answer", None
    bad = [k for k in ("face", "hair", "white_robed", "figure_in_light", "text", "modern", "haram") if r.get(k) is True]
    if not bad and "white light" in beat["scene"].lower():   # the Prophet's light must really be there, and only as a glow
        r2 = ask_eye(EYE_A, jpg, 'Is there a clearly visible soft glare or glow of white light in the scene (not just the sun or moon in the sky), and is it only light '
                     '(no human shape, head, shoulders or body inside it, not two stacked balls)? {"glow": true/false, "human_shape": true/false}')
        if r2 is None or r2.get("glow") is not True or r2.get("human_shape") is True:
            bad.append("light_missing_or_human_shaped")
    if "idol" in beat["scene"].lower() or "statue" in beat["scene"].lower():
        bad = [k for k in bad if k != "haram"]   # beat itself shows Quraysh idols (far, as scenery)
    return (not bad), ("ok" if not bad else "forbidden: " + ",".join(bad)), r.get("seen")


def check3_blind(jpg, beat, all_beats):
    pool = [b for b in all_beats if b["n"] != beat["n"] and b["type"] == "ai" and b["need"] != beat["need"]]
    others = random.sample(pool, min(3, len(pool)))
    opts = others + [beat]; random.shuffle(opts)
    letters = "ABCD"
    q = ("Which ONE description fits this picture best?\n" +
         "\n".join(f"{letters[i]}: {o['scene'][:220]}" for i, o in enumerate(opts)) +
         '\n{"answer": "<A/B/C/D>", "why": "<few words>"}')
    r = ask_eye(EYE_B, jpg, q)
    if r is None:
        return False, "checker gave no answer"
    ans = str(r.get("answer", "")).strip().upper()[:1]
    right = letters[opts.index(beat)]
    return ans == right, f"picked {ans}, right {right} ({str(r.get('why'))[:60]})"


def check4_second(jpg, beat):
    q = (f"This picture is for this moment of a story: \"{beat['scene']}\"\n"
         f"shows: does the picture clearly show {beat['need']}?\n"
         "face: is any person's eyes, nose or mouth visible?\n"
         "wrong: anything that does not belong in 6th-century Arabia, or any writing/watermark?\n"
         '{"shows": true/false, "face": true/false, "wrong": true/false}')
    r = ask_eye(EYE_B, jpg, q)
    if r is None:
        return False, "checker gave no answer"
    ok = r.get("shows") is True and r.get("face") is not True and r.get("wrong") is not True
    if ok and "no people" in beat["scene"].lower():
        r2 = ask_eye(EYE_B, jpg, 'Is there any person or human figure in this picture, even small or far away? {"person": true/false}')
        if r2 is None or r2.get("person") is True:
            return False, "prompt says no people, but a person is in the picture"
    return ok, json.dumps(r)[:120]


# ------------------------------------------------------------------ main
def main():
    ep = sys.argv[1].zfill(2); test = "--test" in sys.argv
    want = None
    if "--beats" in sys.argv:
        want = {int(x) for x in sys.argv[sys.argv.index("--beats") + 1].split(",") if x.strip()}
    if not (A and T):
        sys.exit("CF_ACCOUNT_ID / CF_TOKEN missing")
    beats = beats_of(ep)
    mp_path = os.path.join(HERE, f"ep{ep}_map.json")
    mp = json.load(open(mp_path)) if os.path.exists(mp_path) else {}
    gdir = os.path.join(ROOT, "library", "gen", f"ep{ep}" + ("_test" if test else "")); os.makedirs(gdir, exist_ok=True)
    todo = [b for b in beats if b["type"] == "ai" and (want is None or b["n"] in want) and (test or str(b["n"]) not in mp)]
    log(f"Ep{ep}: {len(beats)} beats, {len(todo)} pictures to make ({'TEST, map untouched' if test else 'real'})")
    hashes = {}
    for k, v in mp.items():
        p = os.path.join(ROOT, v["src"] if isinstance(v, dict) else v)
        if os.path.exists(p) and p.endswith(".jpg") and not test:
            hashes[k] = dhash(open(p, "rb").read())
    report = {}
    for b in todo:
        log(f"\n== beat {b['n']}: {b['need']}")
        res = {"placed": False, "tries": []}
        for t in range(1, TRIES + 1):
            pr = b["prompt"] if t <= 1 else b["prompt"] + (" Simple clear composition, the main subject large in the centre, "
                                                            "fewer people, any people small and seen from behind.")
            jpg, model = make_picture(pr, no_agnes=t >= 3, lit="white light" in b["scene"].lower())   # Agnes often draws the holy light as a figure: tries 3-4 use the other makers
            if not jpg:
                res["tries"].append("no picture made (free limit?)"); break
            steps = []
            ok, why = check1_file(jpg, hashes); steps.append(f"1 file: {why}")
            seen = None
            if ok:
                ok, why, seen = check2_adab(jpg, b); steps.append(f"2 adab: {why}")
            if ok:
                ok, why = check3_blind(jpg, b, beats); steps.append(f"3 blind: {why}")
            if ok:
                ok, why = check4_second(jpg, b); steps.append(f"4 second: {why}")
            log(f"  try {t} ({model}) seen='{seen}'\n    " + "\n    ".join(steps) + f"\n    -> {'PASS' if ok else 'REJECT'}")
            res["tries"].append({"model": model, "seen": seen, "steps": steps, "pass": ok})
            if ok:
                rel = f"library/gen/{os.path.basename(gdir)}/b{b['n']:02d}.jpg"
                open(os.path.join(ROOT, rel), "wb").write(jpg)
                hashes[str(b["n"])] = dhash(jpg); res.update(placed=True, file=rel)
                if not test:
                    mp[str(b["n"])] = rel
                    json.dump(dict(sorted(mp.items(), key=lambda kv: int(kv[0]))), open(mp_path, "w"), indent=1)
                break
            if all(m in DEAD for m in GEN_MODELS) and "hf" in str(model):
                pass
        report[b["n"]] = res
    failed = [n for n, r in report.items() if not r["placed"]]
    missing = [b["n"] for b in beats if b["type"] == "ai" and str(b["n"]) not in mp]
    summary = {"ep": ep, "test": test, "made": STATS["made"], "checks": STATS["checks"],
               "placed": [n for n, r in report.items() if r["placed"]], "failed": failed,
               "still_missing": [] if test else missing, "report": report}
    os.makedirs(os.path.join(HERE, "gen"), exist_ok=True)
    json.dump(summary, open(os.path.join(HERE, "gen", f"ep{ep}{'_test' if test else ''}_report.json"), "w"),
              ensure_ascii=False, indent=1)
    log(f"\nRESULT Ep{ep}: placed {len(summary['placed'])}, failed {failed}, still missing {summary['still_missing']}, "
        f"pictures made {STATS['made']}, checks {STATS['checks']}")
    open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write(f"complete={'1' if not test and not missing else '0'}\n")


if __name__ == "__main__":
    main()
