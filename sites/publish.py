#!/usr/bin/env python3
"""Tayyar article Blogger par daalta hai (API v3) aur About/Contact/Privacy pages banata hai.
Secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, BLOGGER_REFRESH. Run: publish.py facts|stars [check]"""
import html, json, os, sys, urllib.parse, urllib.request
from render import HERE, SITES, post_html
API = "https://www.googleapis.com/blogger/v3/"


def token():
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
                                "refresh_token": os.environ["BLOGGER_REFRESH"].strip(), "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d, timeout=30))["access_token"]


def api(tok, path, body=None):
    r = urllib.request.Request(API + path, data=body and json.dumps(body).encode(),
                               headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=60))


def pages(site):
    s = SITES[site]
    return {
        "About": f"<p>{s['about']}</p><p>{s['name']} is an independent website. Articles are written with the help of AI tools from published sources, "
                 "and every article is checked against those sources before it goes online. The sources are listed at the end of each article. "
                 "Photos come from Wikimedia Commons under free licences, with the photographer and licence named below each one.</p>"
                 "<p>If you find a mistake, please leave a comment under the article and we will correct it.</p>",
        "Contact": "<p>For corrections, questions or photo credits, leave a comment under any article.</p>",
        "Privacy Policy": f"<p>This policy explains how {s['name']} handles information.</p><h2>What we collect</h2><p>We do not ask visitors to register. "
                 "If you leave a comment, the name and text you enter are stored by Blogger, a Google service that hosts this site.</p>"
                 "<h2>Cookies and advertising</h2><p>Third-party vendors, including Google, use cookies to serve ads based on a user's prior visits to this "
                 "website or other websites. Google's use of advertising cookies enables it and its partners to serve ads based on visits to this and other sites. "
                 'You can opt out of personalised advertising at <a href="https://www.google.com/settings/ads">Ads Settings</a>, or at '
                 '<a href="https://www.aboutads.info">www.aboutads.info</a> for other vendors.</p><h2>Hosting and statistics</h2><p>Blogger and Google may log '
                 "standard data such as IP address, browser and pages viewed to run and protect the service. See the "
                 '<a href="https://policies.google.com/privacy">Google Privacy Policy</a>.</p><h2>Links</h2><p>Articles link to other websites. '
                 "Their own policies apply there.</p>"}


def main(site, mode=""):
    if not os.environ.get("BLOGGER_REFRESH", "").strip():
        print("Blogger login abhi nahi hua: kuch post nahi kiya"); return
    tok = token()
    blogs = api(tok, "users/self/blogs").get("items", [])
    print("BLOGS:", [(b["name"], b["url"]) for b in blogs])
    b = next((b for b in blogs if b["name"].strip().lower() == SITES[site]["name"].lower()), None)
    if not b:
        sys.exit(f"'{SITES[site]['name']}' naam ka blog nahi mila")
    if mode == "check":
        return
    have = {p["title"] for p in api(tok, f"blogs/{b['id']}/pages").get("items", [])}
    for t, c in pages(site).items():
        if t not in have:
            print("PAGE:", api(tok, f"blogs/{b['id']}/pages", {"title": t, "content": c})["url"])
    d = os.path.join(HERE, site, "posts")
    for f in sorted(os.listdir(d)):
        p = f.endswith(".json") and json.load(open(os.path.join(d, f)))
        if p and not p.get("live"):
            r = api(tok, f"blogs/{b['id']}/posts/", {"title": p["title"], "content": f'<p class="desc">{html.escape(p["desc"])}</p>' + post_html(p), "labels": p["labels"]})
            p["live"] = r["url"]
            json.dump(p, open(os.path.join(d, f), "w"), indent=1, ensure_ascii=False)
            print("LIVE:", r["url"]); return
    print("koi tayyar article nahi")


if __name__ == "__main__":
    main(*sys.argv[1:3])
