#!/usr/bin/env python3
"""Article JSON -> HTML (Blogger post aur preview dono yahi istemal karte hain)."""
import datetime as dt, html, json, os, re, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
SITES = {"facts": {"name": "Curious Orbit Facts", "nav": ["Animals", "Space"],
                   "about": "Clear answers to curious questions about animals and space, checked against the sources we list."},
         "stars": {"name": "Leading Men News", "nav": ["Film", "Music", "Sport"],
                   "about": "Work and career news about the world's best-known men in film, music and sport. No rumours, no gossip."}}
e = html.escape


def md(t):
    out, ul = [], []
    def flush():
        if ul:
            out.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in ul) + "</ul>"); ul.clear()
    for b in re.split(r"\n+", t.replace("**", "")):
        b = b.strip()
        if re.match(r"[-*•] ", b):
            ul.append(b[2:].strip()); continue
        flush()
        if b.startswith("#"):
            out.append(f"<h2>{e(b.lstrip('# '))}</h2>")
        elif b:
            out.append(f"<p>{e(b)}</p>")
    flush()
    return "\n".join(out)


def post_html(p, img=None):
    q = p["picture"]
    fig = q and (f'<figure><img src="{e(img or q["url"])}" alt="{e(q["alt"])}"><figcaption>Photo: {e(q["by"])}, '
                 f'<a href="{e(q["licence_url"] or q["page"])}">{e(q["licence"])}</a>, via <a href="{e(q["page"])}">Wikimedia Commons</a></figcaption></figure>')
    src = "".join(f'<li><a href="{e(u)}">{e(n)}</a></li>' for n, u in p["sources"])
    return f'{fig or ""}<div class="txt">{md(p["body"])}</div><div class="src"><h2>Sources</h2><ul>{src}</ul></div>'


def preview(site, out, ps=None):
    from PIL import Image
    s, d = SITES[site], os.path.join(HERE, site, "posts")
    ps = ps or [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")]
    os.makedirs(out, exist_ok=True)
    for n, p in enumerate(ps):
        if p["picture"] and not os.path.exists(f"{out}/{n}.jpg"):
            raw = f"{out}/{n}.raw"
            open(raw, "wb").write(urllib.request.urlopen(urllib.request.Request(p["picture"]["url"], headers={"User-Agent": "FactSiteBot/1.0"})).read())
            im = Image.open(raw).convert("RGB"); im.thumbnail((1280, 1280)); im.save(f"{out}/{n}.jpg", quality=82); os.remove(raw)
    day = lambda p: dt.date.fromisoformat(p["made"]).strftime("%-d %B %Y")  # noqa: E731
    card = lambda n, p, h: (f'<a href="#post-{n}"><img src="{n}.jpg" alt="{e((p["picture"] or {}).get("alt", ""))}"><div><span class="tag">{e(p["labels"][0])}</span>'  # noqa: E731
                            f'<{h}>{e(p["title"])}</{h}><p>{e(p["desc"])}</p></div></a>')
    arts = "".join(f'<main id="post-{n}" hidden><article class="in"><div class="top"><span class="tag">{e(p["labels"][0])}</span><h1>{e(p["title"])}</h1>'
                   f'<p class="desc">{e(p["desc"])}</p><p class="meta">{day(p)}</p></div>{post_html(p, f"{n}.jpg")}</article></main>' for n, p in enumerate(ps))
    fonts = "https://fonts.googleapis.com/css2?family=Archivo+Narrow:wght@700&family=Familjen+Grotesk:wght@700&family=Source+Sans+3:wght@400;600&display=swap"
    page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{s["name"]}</title>
<meta name="claude:search" content="A preview of an article website: {s["about"]} The home page shows the newest article large with a photo, more articles in a grid, and each opens to a full article with sources.">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="{fonts}"><style>{open(HERE + "/style.css").read()}</style></head>
<body class="{site}"><header><div class="in"><a class="logo" href="#home">{s["name"]}<i></i></a><nav>{"".join(f'<a href="#home">{x}</a>' for x in s["nav"])}<a href="#about">About</a></nav></div></header>
<main id="home"><section class="lead">{card(0, ps[0], "h1")}</section><section class="new in"><h2>More to read</h2><div class="grid">{"".join(card(n, p, "h3") for n, p in enumerate(ps) if n)}</div></section></main>
{arts}
<footer id="about"><div class="in"><p>{s["about"]} Articles are written with the help of AI and checked against the sources listed under each one.</p><nav><a href="#about">About</a></nav></div></footer>
<script>{{const go=()=>{{const h=location.hash.slice(1),v=document.getElementById(h),m=v&&v.tagName=="MAIN"?v:document.getElementById("home");for(const x of document.querySelectorAll("main"))x.hidden=x!==m;if(h!="about")scrollTo(0,0);else v.scrollIntoView()}};addEventListener("hashchange",go);go()}}</script></body></html>'''
    open(f"{out}/index.html", "w").write(page)


if __name__ == "__main__":
    preview(sys.argv[1], sys.argv[2])
