"""Facebook pages and Instagram (@islamiwaqiat9) comments through Composio, for yt_comments.py.
fetch(ch) -> (unanswered items, {post id: caption}); post(ch, comment_id, text). Never deletes or hides anything."""
import json
import yt_upload as Y

PAGES = {"fb": "1560061957181011", "fbadalat": "1491929814007980", "fbusdin": "1589723437550167",
         "fbsocho": "1598469720011874"}   # Islamic Waqiat, Sher Ki Adalat, Us Din Kya Hua Tha, Zara Socho (first named Dimag Lagao)
IG_USER = "islamiwaqiat9"


def run(slug, args):
    out = Y.tool("COMPOSIO_MULTI_EXECUTE_TOOL", {"tools": [{"tool_slug": slug, "arguments": args}],
               "sync_response_to_workbench": False, "thought": "Islamic Waqiat comments"})
    res = ((out.get("data") or {}).get("results") or [{}])[0]
    resp = res.get("response") or {}
    if not resp.get("successful"):
        raise RuntimeError(f"{slug} failed: {json.dumps(res)[:400]}")
    return resp.get("data") or {}


def paged(slug, args):
    after = None
    while True:
        d = run(slug, {**args, **({"after": after} if after else {})})
        rows = d.get("data") or []
        yield from rows
        new = ((d.get("paging") or {}).get("cursors") or {}).get("after")
        if len(rows) < args["limit"] or not new or new == after:
            return
        after = new


def fb_threads(page):
    posts, until = {}, None
    while True:   # this tool has no cursor: walk back in time
        rows = run("FACEBOOK_GET_PAGE_POSTS", {"page_id": page, "limit": 100, **({"until": until} if until else {}),
                   "fields": "id,message,created_time,comments.summary(true).limit(0)"}).get("data") or []
        fresh = [p for p in rows if p["id"] not in posts]
        posts.update({p["id"]: p for p in fresh})
        if len(rows) < 100 or not fresh:
            break
        until = min(p["created_time"] for p in rows)
    print("POSTS", len(posts))
    for p in posts.values():
        if not ((p.get("comments") or {}).get("summary") or {}).get("total_count"):
            continue
        cs = [{"id": c["id"], "parent": (c.get("parent") or {}).get("id"), "at": c["created_time"],
               "text": c.get("message") or "(sticker/photo)", "author": (c.get("from") or {}).get("name", ""),   # viewers' names are hidden
               "me": (c.get("from") or {}).get("id") == page}
              for c in paged("FACEBOOK_GET_COMMENTS", {"object_id": p["id"], "page_id": page, "limit": 100, "filter": "stream",
                             "fields": "id,message,created_time,from,parent"})]
        yield p["id"], p.get("message") or "", cs


def ig_threads():
    media = list(paged("INSTAGRAM_GET_IG_USER_MEDIA", {"ig_user_id": "me", "limit": 100, "fields": "id,caption,comments_count"}))
    print("POSTS", len(media))
    for m in media:
        if not m.get("comments_count"):
            continue
        rows = list(paged("INSTAGRAM_GET_IG_MEDIA_COMMENTS", {"ig_media_id": m["id"], "limit": 100,
                          "fields": "id,text,username,timestamp,from,replies{id,text,username,timestamp}"}))
        # Instagram lists our own replies both at the top level (with a name) and nested (without one)
        name = {c["id"]: c.get("username") or (c.get("from") or {}).get("username", "") for c in rows}
        parent = {}
        for c in rows:
            for r in (c.get("replies") or {}).get("data") or []:
                parent[r["id"]] = c["id"]
                if r["id"] not in name:
                    name[r["id"]] = r.get("username", "")
                    rows.append(r)
        yield m["id"], m.get("caption") or "", [
            {"id": c["id"], "parent": parent.get(c["id"]), "at": c["timestamp"], "text": c.get("text") or "(sticker/photo)",
             "author": name[c["id"]], "me": name[c["id"]] == IG_USER} for c in rows]


def fetch(ch):
    items, titles = [], {}
    for pid, caption, cs in (fb_threads(PAGES[ch]) if ch in PAGES else ig_threads()):
        by = {c["id"]: c for c in cs}

        def root(c):
            while c["parent"] in by:
                c = by[c["parent"]]
            return c["id"]
        mine = {}   # thread -> time of our last reply
        for c in cs:
            if c["me"]:
                mine[root(c)] = max(mine.get(root(c), ""), c["at"])
        for c in sorted(cs, key=lambda c: c["at"]):
            if c["me"] or c["at"] <= mine.get(root(c), ""):
                continue
            kind = "R" if c["parent"] else "C"
            # Instagram only takes replies on the top comment
            items.append({"kind": kind, "id": root(c) if ch == "ig" else c["id"], "video": pid, "author": c["author"], "text": c["text"]})
            titles[pid] = caption[:420]
            print(kind, items[-1]["id"], "|", pid, "|", (c["author"] or "viewer") + ":", c["text"].replace("\n", " ")[:300])
    print("NEED", len(items))
    return items, titles


def post(ch, cid, text):
    if ch in PAGES:
        return run("FACEBOOK_CREATE_COMMENT", {"object_id": cid, "page_id": PAGES[ch], "message": text})
    return run("INSTAGRAM_POST_IG_COMMENT_REPLIES", {"ig_comment_id": cid, "message": text})
