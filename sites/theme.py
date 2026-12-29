#!/usr/bin/env python3
"""Blogger theme (XML) banata hai: python3 sites/theme.py facts out.xml"""
import sys, xml.dom.minidom
from render import HERE, SITES
FONTS = "https://fonts.googleapis.com/css2?family=Archivo+Narrow:wght@700&amp;family=Familjen+Grotesk:wght@700&amp;family=Source+Sans+3:wght@400;600&amp;display=swap"
EXTRA = """
.widget,.section{margin:0}.txt img{height:auto}.more{display:inline-block;margin-top:36px;font-weight:600;line-height:44px}
.comments,.cm{max-width:700px;margin:36px auto 0}.cm h2{font-size:24px}.status-msg-wrap{padding:24px 0}
.lead .noimg,.grid .noimg{background:#333}.post-body>.desc{max-width:700px;margin:0 auto 24px}.post-body.pg{max-width:700px;margin:24px auto}
.pg h2{font-size:25px;margin:28px 0 8px}.pg a{color:var(--link)}
"""


def theme(site):
    s = SITES[site]
    css = open(HERE + "/style.css").read() + EXTRA
    nav = "".join(f"<a expr:href='data:blog.homepageUrl + &quot;search/label/{x}&quot;'>{x}</a>" for x in s["nav"])
    page = lambda u, n: f"<a expr:href='data:blog.homepageUrl + &quot;p/{u}.html&quot;'>{n}</a>"  # noqa: E731
    card = lambda h: ("<a expr:href='data:post.url'><b:if cond='data:post.featuredImage'>"  # noqa: E731
                      "<img expr:alt='data:post.title' expr:src='resizeImage(data:post.featuredImage, 1200, &quot;3:2&quot;)'/><b:else/><span class='noimg'/></b:if>"
                      "<div><b:if cond='data:post.labels'><b:loop index='n' values='data:post.labels' var='label'><b:if cond='data:n == 0'><span class='tag'><data:label.name/></span></b:if></b:loop></b:if>"
                      f"<{h}><data:post.title/></{h}><p><b:eval expr='snippet(data:post.body, {{length: 130, links: false, linebreaks: false}})'/></p></div></a>")
    return f"""<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE html>
<html b:css='false' b:defaultwidgetversion='2' b:layoutsVersion='3' b:responsive='true' b:templateVersion='1.0.0' expr:dir='data:blog.languageDirection' lang='en' xmlns='http://www.w3.org/1999/xhtml' xmlns:b='http://www.google.com/2005/gml/b' xmlns:data='http://www.google.com/2005/gml/data' xmlns:expr='http://www.google.com/2005/gml/expr'>
<head>
<meta content='width=device-width,initial-scale=1' name='viewport'/>
<title><data:view.title.escaped/></title>
<b:include data='blog' name='all-head-content'/>
<link href='{FONTS}' rel='stylesheet'/>
<b:skin version='1.0.0'><![CDATA[
{css}
]]></b:skin>
</head>
<body class='{site}'>
<header><div class='in'><a class='logo' expr:href='data:blog.homepageUrl'><data:blog.title/><i/></a><nav>{nav}{page("about", "About")}</nav></div></header>
<b:section id='main' maxwidgets='1' showaddelement='no'>
<b:widget id='Blog1' locked='true' title='Blog Posts' type='Blog' version='2'>
<b:includable id='main' var='top'>
<b:if cond='data:view.isMultipleItems'>
<b:if cond='data:posts.empty'><div class='new in'><h2>No articles found</h2></div></b:if>
<b:if cond='data:view.isHomepage'>
<section class='lead'><b:loop index='i' values='data:posts' var='post'><b:if cond='data:i == 0'>{card("h1")}</b:if></b:loop></section>
<section class='new in'><h2>More to read</h2><div class='grid'><b:loop index='i' values='data:posts' var='post'><b:if cond='data:i != 0'>{card("h3")}</b:if></b:loop></div><b:include name='older'/></section>
<b:else/>
<section class='new in'><h2><data:view.title/></h2><div class='grid'><b:loop values='data:posts' var='post'>{card("h3")}</b:loop></div><b:include name='older'/></section>
</b:if>
<b:else/>
<b:loop values='data:posts' var='post'>
<article class='in'>
<div class='top'><b:if cond='data:view.isPost and data:post.labels'><b:loop index='n' values='data:post.labels' var='label'><b:if cond='data:n == 0'><span class='tag'><data:label.name/></span></b:if></b:loop></b:if><h1><data:post.title/></h1>
<b:if cond='data:view.isPost'><p class='meta'><b:eval expr='format(data:post.date, &quot;d MMMM yyyy&quot;)'/></p></b:if></div>
<b:if cond='data:view.isPage'><div class='post-body pg'><data:post.body/></div><b:else/><div class='post-body'><data:post.body/></div></b:if>
<b:if cond='data:view.isPost'><div class='cm'><b:include data='post' name='commentPicker'/></div></b:if>
</article>
</b:loop>
</b:if>
</b:includable>
<b:includable id='older'><b:if cond='data:olderPageUrl'><a class='more' expr:href='data:olderPageUrl'>Older articles</a></b:if></b:includable>
</b:widget>
</b:section>
<footer><div class='in'><p>{s["about"]} Articles are written with the help of AI and checked against the sources listed under each one.</p><nav>{page("about", "About")}{page("contact", "Contact")}{page("privacy-policy", "Privacy")}</nav></div></footer>
</body>
</html>
"""


if __name__ == "__main__":
    x = theme(sys.argv[1])
    xml.dom.minidom.parseString(x.encode())
    open(sys.argv[2], "w").write(x)
    print("OK", len(x))
