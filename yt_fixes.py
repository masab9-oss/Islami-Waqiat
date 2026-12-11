"""Ek dafa ke channel fixes (Masab ne 11 Dec ko OK kiya). Jo ho jaye long/fixes_done.json mein likha jata hai.

1. Purane Seerah Shorts ke title "Qist N" se sawal wale title. Video ka POORA snippet wapas bheja jata hai
   (defaultLanguage/defaultAudioLanguage = ur pakka), phir check ke language ur hi hai.
2. Channel description + keywords (brandingSettings; videos ko haath nahi lagta).
"""
import json, os, sys
from yt_upload import proxy, proxy_channel, CHANNELS

DONE = "long/fixes_done.json"
SHORTS = {  # video id -> (naya title, description mein purani->nayi link)
    "nBhiDw-FiK8": ("Isai Rahib Ne 12 Saal Ke Bachay Mein Kya Pehchana? | Seerat un Nabi ﷺ #Shorts",
                    ("SSegVO1hkuk", "-dVhyb2sHUo")),
    "inMO4MfqJ0M": ("Makkah Ki Sab Se Ameer Khatoon Ne Rishta Kyun Bheja? | Seerat un Nabi ﷺ #Shorts", None),
    "68jLaomnsz8": ("Hajr-e-Aswad Par Talwarein Kyun Nikal Aayin? | Seerat un Nabi ﷺ #Shorts", None),
    "Zt_YcJADzuE": ("Ghar-e-Hira Mein Us Raat Kya Hua? | Seerat un Nabi ﷺ #Shorts", None),
}
CHANNEL_DESC = """Islami Waqiat: Seerat un Nabi ﷺ aur Quran o Hadith ke sachay waqiat, aasan Urdu mein.

▶ Seerat un Nabi ﷺ series: har qist tarteeb se. Nayi qist raat 8:30 baje (Pakistan time).
▶ Roz Shorts: Anbiya (AS) ke qissay, Quran aur Hadith ke waqiat.

سیرت النبی ﷺ اور قرآن و حدیث کے سچے واقعات، آسان اردو میں۔ ہر قسط ترتیب سے، نئی قسط رات ساڑھے آٹھ بجے۔

Poori Seerah series: https://www.youtube.com/playlist?list=PLU5OqG9bXwYs
Subscribe karein taake koi qist na chhoote."""
KEYWORDS = ('"seerat un nabi" "seerah in urdu" "islamic stories in urdu" "qasas ul anbiya" '
            '"islami waqiat" "prophet stories" "سیرت النبی"')


def data(r):
    return r.get("data", r) if isinstance(r, dict) else r


PL = "PLU5OqG9bXwYs"


def short_desc(ep, long_id):
    # ep_short.py wala hi format; GET ka text proxy se ghalat encoding mein aata hai, is liye khud banao
    return (f"\u25b6 Poori video (Seerat un Nabi Qist {int(ep)}, Seerat un Nabi \ufdfa qist {int(ep)}): https://youtu.be/{long_id}\n"
            f"\u25b6 Poori Seerah series: https://www.youtube.com/playlist?list={PL}\n"
            "\n#Shorts #SeeratUnNabi #Seerah #IslamicStory #IslamiWaqiat")


def same(got, want):
    return got == want or got == want.encode("utf-8").decode("latin-1", "replace")


def retitle(vid, title, swap):
    r = data(proxy("GET", "/youtube/v3/videos", params=[("part", "snippet", "query"), ("id", vid, "query")]))
    items = (r or {}).get("items") or []
    if not items:
        raise SystemExit(f"{vid}: video nahi mili: {str(r)[:300]}")
    sn = items[0]["snippet"]
    ep = EP_OF[vid]
    long_id = json.load(open("long/youtube.json"))["episodes"][ep]
    new = {"title": title[:100], "description": short_desc(ep, long_id), "categoryId": sn.get("categoryId", "27"),
           "tags": [t for t in sn.get("tags", []) if t.isascii()] or
                   ["seerat un nabi", "seerah", "islamic stories in urdu", "islami waqiat", "shorts"],
           "defaultLanguage": "ur", "defaultAudioLanguage": "ur"}
    u = data(proxy("PUT", "/youtube/v3/videos", params=[("part", "snippet", "query")],
                   body={"id": vid, "snippet": new}))
    got = (u or {}).get("snippet") or {}
    if not same(got.get("title"), new["title"]):
        raise SystemExit(f"{vid}: title nahi badla: {str(u)[:400]}")
    langs = (got.get("defaultLanguage"), got.get("defaultAudioLanguage"))
    print(vid, "-> title + description set | languages:", langs)
    if not all((l or "").startswith("ur") for l in langs):
        raise SystemExit(f"::error::{vid} language ur nahi rahi: {langs}. Studio mein theek karein!")


EP_OF = {"nBhiDw-FiK8": "03", "inMO4MfqJ0M": "04", "68jLaomnsz8": "05", "Zt_YcJADzuE": "06"}


def comment(vid):
    """Short ke neeche channel ki taraf se comment: poori qist ka link (Related video API se nahi lagta)."""
    ep = EP_OF[vid]
    long_id = json.load(open("long/youtube.json"))["episodes"][ep]
    text = f"▶ Poori qist yahan dekhein (Seerat un Nabi ﷺ qist {int(ep)}): https://youtu.be/{long_id}"
    r = data(proxy("POST", "/youtube/v3/commentThreads", params=[("part", "snippet", "query")],
                   body={"snippet": {"channelId": CHANNELS["islami"], "videoId": vid,
                                     "topLevelComment": {"snippet": {"textOriginal": text}}}}))
    if not (r or {}).get("id"):
        raise SystemExit(f"{vid}: comment nahi laga: {str(r)[:300]}")
    print(vid, "comment:", text)


def channel():
    r = data(proxy("GET", "/youtube/v3/channels", params=[("part", "brandingSettings", "query"),
                                                          ("mine", "true", "query")]))
    ch = r["items"][0]
    bs = ch.get("brandingSettings", {})
    bs.setdefault("channel", {})
    bs["channel"]["description"] = CHANNEL_DESC
    bs["channel"]["keywords"] = KEYWORDS
    bs["channel"]["defaultLanguage"] = "ur"
    bs.pop("image", None)
    bs.pop("hints", None)
    u = data(proxy("PUT", "/youtube/v3/channels", params=[("part", "brandingSettings", "query")],
                   body={"id": ch["id"], "brandingSettings": bs}))
    if not same(((u or {}).get("brandingSettings") or {}).get("channel", {}).get("description"), CHANNEL_DESC):
        raise SystemExit(f"channel description nahi badli: {str(u)[:400]}")
    print("channel description set")


def main():
    chans = proxy_channel()
    if [c[0] for c in chans] != [CHANNELS["islami"]]:
        raise SystemExit(f"Composio ka YouTube abhi {chans} hai, Islami Waqiat nahi. Kuch nahi badla.")
    done = json.load(open(DONE)) if os.path.exists(DONE) else []
    for vid, (title, swap) in SHORTS.items():
        if vid not in done:
            retitle(vid, title, swap)
            done.append(vid)
            json.dump(done, open(DONE, "w"), indent=1)
    for vid in EP_OF:
        if "c:" + vid not in done:
            comment(vid)
            done.append("c:" + vid)
            json.dump(done, open(DONE, "w"), indent=1)
    if "channel" not in done:
        channel()
        done.append("channel")
        json.dump(done, open(DONE, "w"), indent=1)


if __name__ == "__main__":
    main()
