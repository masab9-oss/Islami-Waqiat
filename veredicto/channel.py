"""Veredicto Portugal channel (own login YT_REFRESH_VEREDICTO).
    check | brand | meta NAME | upload NAME FILE PUBLISH_AT | verify VIDEO_ID"""
import json, os, re, sys
import requests
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D))
import yt_upload as Y  # noqa: E402
J = lambda n: json.load(open(f"{D}/{n}", encoding="utf-8"))


def call(m, ep, body=None, **q):
    r = Y.proxy(m, ep, body=body, params=[(k, v, "query") for k, v in q.items()])
    if r["status"] >= 300:
        raise SystemExit(f"{m} {ep} {r['status']} {str(r['data'])[:400]}")
    return r["data"]


def own():
    Y.CUR[0] = "veredicto"
    if not Y.direct("veredicto"):
        raise SystemExit("YT_REFRESH_VEREDICTO missing or not working")
    c = call("GET", "/youtube/v3/channels", part="snippet,brandingSettings,status", mine="true")["items"][0]
    print("CHANNEL", c["id"], c["snippet"]["title"], c["snippet"].get("customUrl"), c["status"].get("longUploadsStatus"))
    if Y.CHANNELS["veredicto"] and c["id"] != Y.CHANNELS["veredicto"] or "veredicto" not in c["snippet"]["title"].lower():
        raise SystemExit("this is another channel: nothing changed")
    return c


def upload(url, path, ctype, **q):
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/" + url, params=dict(q, uploadType="media"), timeout=120,
                      headers={"Authorization": "Bearer " + Y.google_token("veredicto"), "Content-Type": ctype}, data=open(path, "rb").read())
    print(url, r.status_code, "" if r.ok else r.text[:300]); return r


def meta(name):
    m, i = J("yt_meta.json"), J(f"out/{name}_info.json"); v = m[name]
    ts = lambda s: f"{int(s) // 60:02d}:{int(s) % 60:02d}"
    ch = "\n".join(f"{ts(t)} {n}" for t, n in i["chapters"])
    head = f"{v['desc']}\n\n{m['_cta']}\n\nCAPÍTULOS\n{ch}\n\nFONTES\n{v['sources']}\n\n{m['_note']}\n\nFOTOGRAFIAS (Wikimedia Commons, recortadas e animadas)\n"
    size = lambda t: len(t.encode())
    for cut in (60, 40, 26, 0):                               # YouTube allows 5000: grouped by author, shorter file names if needed
        by = {}
        for c in i["credits"]:
            title, rest = c.split(" - ")[0], c.split(" - ", 1)[1].rsplit(", https", 1)[0].split(" - ")[-1]; title = re.sub(r"\.(jpe?g|png)$", "", title, flags=re.I)
            by.setdefault(rest, []).append(title if len(title) <= cut else title[:cut].strip() + "…")
        text = head + "\n".join(f"{k}" + (": " + "; ".join(dict.fromkeys(v)) if cut else f" ({len(v)} fotos)") for k, v in by.items()) + "\nLicenças: creativecommons.org/licenses · Originais: commons.wikimedia.org"
        if size(text) <= 4750:
            break
    if size(text) > 4750:
        raise SystemExit(f"description too long: {len(text)}")
    json.dump({"yt_title": v["title"], "yt_description": text.replace("<", "").replace(">", ""), "yt_tags": v["tags"] + m["_tags"]}, open(f"/tmp/meta_{name}.json", "w"), ensure_ascii=False)
    print("META", v["title"], len(text))


def short(key):
    """meta of a Short: what it tells, the link of the whole video, credits of its photos"""
    x, m = J("shorts.json")[key], J("yt_meta.json"); full = m[x["from"]]; vid = J("uploaded.json")[x["from"]]["id"]; cr = []
    for v in x["v"]:
        if not v.startswith(("ai_", "pic_")):
            s, n = v.rsplit("_", 1); p = J(f"probe/{s}.json")[int(n)]; c = f"{p['title']}, {p['by'] or 'autor desconhecido'}, {p['lic']}"; cr += [c] if c not in cr else []
    text = (f"{x['title']}.\n\n▶ Vídeo completo no canal: https://youtu.be/{vid}\n🇵🇹 Subscreva: https://www.youtube.com/@veredictoportugal\n\n#Portugal #CrimesReais #Shorts\n\n"
            f"A narração usa voz sintética. As imagens criadas com IA estão assinaladas no ecrã." + ("\nFotografias (Wikimedia Commons, recortadas): " + "; ".join(cr) if cr else ""))
    json.dump({"yt_title": x["title"], "yt_description": text.replace("<", "").replace(">", ""), "yt_tags": full["tags"] + m["_tags"]}, open(f"/tmp/meta_{key}.json", "w"), ensure_ascii=False); print(x["at"])


cmd, a = (sys.argv + ["check"])[1], sys.argv[2:]
if cmd == "meta":
    meta(a[0])
elif cmd == "move":                                       # move NAME UTC-time: another publish time for a scheduled video
    own(); u = J("uploaded.json"); x = u[a[0]]; t = call("GET", "/youtube/v3/videos", part="status", id=x["id"])["items"][0]["status"]
    if t["privacyStatus"] != "private":
        raise SystemExit("already public: nothing changed")
    b = {k: t[k] for k in ("license", "embeddable", "publicStatsViewable") if k in t}
    call("PUT", "/youtube/v3/videos", part="status", body={"id": x["id"], "status": dict(b, privacyStatus="private", publishAt=a[1], selfDeclaredMadeForKids=False, containsSyntheticMedia=True)})
    x["at"] = a[1]; json.dump(u, open(D + "/uploaded.json", "w"), indent=1); print("MOVED", a)
elif cmd == "hold":                                       # hold NAME: a scheduled video stays private with no publish time (never deleted), so a better version can take its name
    own(); u = J("uploaded.json"); x = u[a[0]]; t = call("GET", "/youtube/v3/videos", part="status", id=x["id"])["items"][0]["status"]
    if t["privacyStatus"] != "private":
        raise SystemExit("already public: nothing changed")
    b = {k: t[k] for k in ("license", "embeddable", "publicStatsViewable") if k in t}
    call("PUT", "/youtube/v3/videos", part="status", body={"id": x["id"], "status": dict(b, privacyStatus="private", selfDeclaredMadeForKids=False, containsSyntheticMedia=True)})
    t = call("GET", "/youtube/v3/videos", part="status", id=x["id"])["items"][0]["status"]
    if t.get("publishAt") or t["privacyStatus"] != "private":
        raise SystemExit("still scheduled: " + str(t))
    x["at"] = "held"; u[a[0] + "_held_" + x["id"]] = u.pop(a[0]); json.dump(u, open(D + "/uploaded.json", "w"), indent=1); print("HELD", a[0], x["id"], t["privacyStatus"], t.get("publishAt"))
elif cmd == "relink":                                     # relink SHORT: its description points to the video that now has the name
    own(); u = J("uploaded.json"); new = u[J("shorts.json")[a[0]]["from"]]["id"]
    s = call("GET", "/youtube/v3/videos", part="snippet", id=u[a[0]]["id"])["items"][0]["snippet"]; s["description"] = re.sub(r"https://youtu\.be/[\w-]{11}", "https://youtu.be/" + new, s["description"]); s["description"] = re.sub(r"\n[^\n]*recortadas\):\s*$", "", s["description"])  # no credits line without photos
    b = {k: s[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in s}
    call("PUT", "/youtube/v3/videos", part="snippet", body={"id": u[a[0]]["id"], "snippet": b}); s = call("GET", "/youtube/v3/videos", part="snippet", id=u[a[0]]["id"])["items"][0]["snippet"]
    print("RELINKED", new in s["description"], s.get("defaultLanguage"), s.get("defaultAudioLanguage"))
elif cmd == "addtags":                                    # addtags NAME: puts the hashtags of _cta into the description of an uploaded long video
    own(); i = J("uploaded.json")[a[0]]["id"]; s = call("GET", "/youtube/v3/videos", part="snippet", id=i)["items"][0]["snippet"]; cta, h = J("yt_meta.json")["_cta"].rsplit("\n\n", 1)
    if not re.search(r"#\w", s["description"]):
        print("ADDING")
        assert cta in s["description"]; s["description"] = s["description"].replace(cta, cta + "\n\n" + h, 1)
        call("PUT", "/youtube/v3/videos", part="snippet", body={"id": i, "snippet": {k: s[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in s}})
    s = call("GET", "/youtube/v3/videos", part="snippet", id=i)["items"][0]["snippet"]; print("HASHTAGS", re.findall(r"#\w+", s["description"]), len(s.get("tags", [])), "tags")
elif cmd == "short":
    short(a[0])
elif cmd == "verify":
    own(); v = call("GET", "/youtube/v3/videos", part="snippet,status,contentDetails", id=a[0])["items"][0]; s, t = v["snippet"], v["status"]
    print("VERIFY", s["channelTitle"], "|", s["title"], "|", s.get("defaultLanguage"), s.get("defaultAudioLanguage"), "|", t["privacyStatus"], t.get("publishAt"), t.get("uploadStatus"),
          "| kids", t.get("madeForKids"), "| AI label", t.get("containsSyntheticMedia"), "| thumb", "maxres" in s["thumbnails"])
elif cmd == "stats":                                      # stats: views, likes and comments of every uploaded video (read only)
    own(); u = J("uploaded.json"); it = {x["id"]: x for x in call("GET", "/youtube/v3/videos", part="statistics,status", id=",".join(x["id"] for x in u.values()))["items"]}
    for k, x in u.items():
        s = it.get(x["id"], {}); n = s.get("statistics", {}); print("STATS", k, s.get("status", {}).get("privacyStatus"), x["at"], "views", n.get("viewCount"), "likes", n.get("likeCount"), "comments", n.get("commentCount"))
elif cmd == "thumb":
    own(); upload("thumbnails/set", f"{D}/out/{a[0]}_thumb.jpg", "image/jpeg", videoId=a[1])
elif cmd == "brand":
    c = own(); r = upload("channelBanners/insert", D + "/brand/banner.jpg", "image/jpeg"); r.raise_for_status(); bs = c["brandingSettings"]
    bs.setdefault("channel", {}).update(J("channel_meta.json")); bs["channel"].pop("title", None); bs.setdefault("image", {})["bannerExternalUrl"] = r.json()["url"]
    call("PUT", "/youtube/v3/channels", part="brandingSettings", body={"id": c["id"], "brandingSettings": bs}); n = own()["brandingSettings"]["channel"]
    print("NOW", n.get("country"), n.get("defaultLanguage"), n.get("description", "")[:80])
else:
    own()
