"""Portugal Adormecido channel (own login YT_REFRESH_PORTUGAL).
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


HASH = "#Portugal #AldeiasDePortugal #HistóriaDePortugal"      # Masab 27 Dec: keywords AND 2-3 hashtags on every video


def own():
    Y.CUR[0] = "portugal"
    if not Y.direct("portugal"):
        raise SystemExit("YT_REFRESH_PORTUGAL missing or not working")
    c = call("GET", "/youtube/v3/channels", part="snippet,brandingSettings,status", mine="true")["items"][0]
    print("CHANNEL", c["id"], c["snippet"]["title"], c["snippet"].get("customUrl"), c["status"].get("longUploadsStatus"))
    if Y.CHANNELS["portugal"] and c["id"] != Y.CHANNELS["portugal"] or "portugal" not in c["snippet"]["title"].lower():
        raise SystemExit("this is another channel: nothing changed")
    return c


def upload(url, path, ctype, **q):
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/" + url, params=dict(q, uploadType="media"), timeout=120,
                      headers={"Authorization": "Bearer " + Y.google_token("portugal"), "Content-Type": ctype}, data=open(path, "rb").read())
    print(url, r.status_code, "" if r.ok else r.text[:300]); return r


def meta(name):
    m, i = J("yt_meta.json"), J(f"out/{name}_info.json"); v = m[name]
    ts = lambda s: f"{int(s) // 60:02d}:{int(s) % 60:02d}"
    ch = "\n".join(f"{ts(t)} {n}" for t, n in i["chapters"])
    head = f"{v['desc']}\n\n{m['_cta']}\n\n{HASH}\n\nCAPÍTULOS\n{ch}\n\nFONTES\n{v['sources']}\n\n{m['_note']}\n\nFOTOGRAFIAS (Wikimedia Commons, recortadas e animadas)\n"
    size = lambda t: len(t.encode())
    for cut in (60, 40, 26, 0):                               # YouTube allows 5000: grouped by author, shorter file names if needed
        by = {}
        for c in i["credits"]:
            title, rest = c.split(" - ")[0], c.split(" - ", 1)[1].rsplit(", https", 1)[0].split(" - ")[-1]; title = re.sub(r"\.(jpe?g|png)$", "", title, flags=re.I)
            by.setdefault(rest, []).append(title if len(title) <= cut else title[:cut].strip() + "…")
        text = head + "\n".join(f"{k}" + (": " + "; ".join(dict.fromkeys(v)) if cut else f" ({len(v)} fotos)") for k, v in by.items()) + "\nLicenças: creativecommons.org/licenses · Originais: commons.wikimedia.org"
        if size(text) <= 4700:
            break
    if size(text) > 4700:
        raise SystemExit(f"description too long: {len(text)}")
    json.dump({"yt_title": v["title"], "yt_description": text.replace("<", "").replace(">", ""), "yt_tags": v["tags"] + m["_tags"]}, open(f"/tmp/meta_{name}.json", "w"), ensure_ascii=False)
    print("META", v["title"], len(text))


def short(key):
    """meta of a Short: what it tells, the link of the whole video, credits of its photos"""
    x, m = J("shorts.json")[key], J("yt_meta.json"); full = m[x["from"]]; vid = J("uploaded.json")[x["from"]]["id"]; cr = []
    for v in x["v"]:
        if not v.startswith("ai_"):
            s, n = v.rsplit("_", 1); p = J(f"probe/{s}.json")[int(n)]; c = f"{p['title']}, {p['by'] or 'autor desconhecido'}, {p['lic']}"; cr += [c] if c not in cr else []
    text = (f"{x['title']}.\n\n▶ Vídeo completo no canal: https://youtu.be/{vid}\n🇵🇹 Subscreva: https://www.youtube.com/@portugaladormecido\n\n#Portugal #AldeiasDePortugal #HistóriaDePortugal\n\n"
            f"A narração usa voz sintética. As imagens criadas com IA estão assinaladas no ecrã.\nFotografias (Wikimedia Commons, recortadas): " + "; ".join(cr))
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
elif cmd == "replace":                                    # replace OLD NEW: removes a scheduled Short after Masab's yes, only once its successor is on YouTube
    own(); u = J("uploaded.json"); old, new = u[a[0]], u[a[1]]; st = {v["id"]: v["status"] for v in call("GET", "/youtube/v3/videos", part="status", id=old["id"] + "," + new["id"])["items"]}
    if new["id"] not in st or not st[new["id"]].get("publishAt") and st[new["id"]]["privacyStatus"] != "public":
        raise SystemExit("the new one is not ready: nothing removed")
    if st[old["id"]]["privacyStatus"] != "private":
        raise SystemExit("the old one is already public: nothing removed")
    call("DELETE", "/youtube/v3/videos", id=old["id"]); u["removed_" + a[0]] = u.pop(a[0]); json.dump(u, open(D + "/uploaded.json", "w"), indent=1); print("REMOVED", a[0], old["id"], "replaced by", a[1])
elif cmd == "hold":                                       # hold OLD NEW: OLD keeps private and loses its publish time (nothing is deleted), only once NEW is scheduled
    own(); u = J("uploaded.json"); old, new = u[a[0]], u[a[1]]; st = {v["id"]: v["status"] for v in call("GET", "/youtube/v3/videos", part="status", id=old["id"] + "," + new["id"])["items"]}
    if not st[new["id"]].get("publishAt") or st[old["id"]]["privacyStatus"] != "private":
        raise SystemExit("new one not scheduled or old one already public: nothing changed")
    b = {k: st[old["id"]][k] for k in ("license", "embeddable", "publicStatsViewable") if k in st[old["id"]]}
    r = call("PUT", "/youtube/v3/videos", part="status", body={"id": old["id"], "status": dict(b, privacyStatus="private", selfDeclaredMadeForKids=False, containsSyntheticMedia=True)})
    u["held_" + a[0]] = u.pop(a[0]); json.dump(u, open(D + "/uploaded.json", "w"), indent=1); print("HELD", a, r["status"]["privacyStatus"], r["status"].get("publishAt"))
elif cmd == "look":                                       # what tells YouTube where this channel belongs + public numbers of every video
    b = own()["brandingSettings"]["channel"]; print("LOOK channel", b.get("country"), b.get("defaultLanguage"), b.get("keywords", "")[:300]); u = J("uploaded.json"); ids = {v["id"]: k for k, v in u.items() if not k.startswith(("removed_", "held_"))}
    for v in call("GET", "/youtube/v3/videos", part="snippet,status,statistics", id=",".join(ids))["items"]:
        t = v["statistics"]; print("LOOK", ids[v["id"]], v["status"]["privacyStatus"], v["status"].get("publishAt"), "views", t.get("viewCount"), "likes", t.get("likeCount"), "comments", t.get("commentCount"), "|", v["snippet"]["title"], "|", v["snippet"].get("defaultLanguage"), v["snippet"].get("defaultAudioLanguage"), "| tags", len(v["snippet"].get("tags", [])), "|", " ".join(re.findall(r"#\w+", v["snippet"]["description"])))
elif cmd == "retext":                                     # retext NAME: title, first line and tags again from titles.json; both languages are sent along so they stay pt-PT
    own(); x = J("titles.json")[a[0]]; vid = J("uploaded.json")[a[0]]["id"]; o = call("GET", "/youtube/v3/videos", part="snippet", id=vid)["items"][0]["snippet"]; d = re.sub(r"#Portugal #História #Aldeias( #Shorts)?", "#Portugal #AldeiasDePortugal #HistóriaDePortugal", o["description"].replace(o["title"], x["title"]))
    if "#" not in d:
        d = d.replace("\n\nCAPÍTULOS", f"\n\n{HASH}\n\nCAPÍTULOS", 1)
    if x.get("line") and x["line"] in d:
        x["line"] = ""                                    # already there: not twice
    t, d, g = Y.seo_fix(x["title"], x.get("line", "") + ("\n\n" if x.get("line") else "") + d, list(dict.fromkeys(x.get("tags", []) + o.get("tags", [])))); keep, n = [], 0
    for q in g:
        n += len(q) + 3
        keep += [q] if n < 480 else []
    call("PUT", "/youtube/v3/videos", part="snippet", body={"id": vid, "snippet": {"title": t, "description": d, "tags": keep, "categoryId": o["categoryId"], "defaultLanguage": "pt-PT", "defaultAudioLanguage": "pt-PT"}}); print("RETEXT", a[0], t, "|", d[:120].replace("\n", " / "))
elif cmd == "short":
    short(a[0])
elif cmd == "verify":
    own(); v = call("GET", "/youtube/v3/videos", part="snippet,status,contentDetails", id=a[0])["items"][0]; s, t = v["snippet"], v["status"]
    print("VERIFY", s["channelTitle"], "|", s["title"], "|", s.get("defaultLanguage"), s.get("defaultAudioLanguage"), "|", t["privacyStatus"], t.get("publishAt"), t.get("uploadStatus"),
          "| kids", t.get("madeForKids"), "| AI label", t.get("containsSyntheticMedia"), "| thumb", "maxres" in s["thumbnails"])
elif cmd == "thumb":
    own(); upload("thumbnails/set", f"{D}/out/{a[0]}_thumb.jpg", "image/jpeg", videoId=a[1])
elif cmd == "brand":
    c = own(); r = upload("channelBanners/insert", D + "/brand/banner.jpg", "image/jpeg"); r.raise_for_status(); bs = c["brandingSettings"]
    bs.setdefault("channel", {}).update(J("channel_meta.json")); bs["channel"].pop("title", None); bs.setdefault("image", {})["bannerExternalUrl"] = r.json()["url"]
    call("PUT", "/youtube/v3/channels", part="brandingSettings", body={"id": c["id"], "brandingSettings": bs}); n = own()["brandingSettings"]["channel"]
    print("NOW", n.get("country"), n.get("defaultLanguage"), n.get("description", "")[:80])
else:
    own()
