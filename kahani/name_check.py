"""Check if YouTube handles are taken and if channels with the same name exist (read-only)."""
import json, os, sys, urllib.parse, urllib.request

def token():
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                "refresh_token": os.environ["YT_REFRESH_ISLAMI"], "grant_type": "refresh_token"}).encode()
    return json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", d, timeout=30).read())["access_token"]

T = token()
def api(path, **q):
    u = "https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(q)
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": "Bearer " + T}), timeout=30).read())

for name in sys.argv[1].split(";"):
    handle = "@" + name.replace(" ", "")
    h = api("channels", part="snippet", forHandle=handle)
    taken = bool(h.get("items"))
    s = api("search", part="snippet", type="channel", q=name, maxResults=5)
    similar = [it["snippet"]["channelTitle"] for it in s.get("items", [])]
    ids = ",".join(it["id"]["channelId"] for it in s.get("items", []))
    for c in (api("channels", part="snippet,statistics", id=ids).get("items", []) if ids else []):
        st = c["statistics"]
        print(f"CHANNEL {c['snippet']['title']} | {c['snippet'].get('customUrl')} | since {c['snippet']['publishedAt'][:10]} | "
              f"subs {st.get('subscriberCount')} views {st.get('viewCount')} videos {st.get('videoCount')} | {c['snippet']['description'][:90]!r}")
    print(f"NAME {name} | handle {handle} taken={taken} | similar channels: {similar}")
