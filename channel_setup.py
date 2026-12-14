"""One-off: set a channel's description/keywords/country/language with Masab's own token (keeps banner)."""
import json, sys
import yt_upload as y

ch, cid = sys.argv[1], sys.argv[2]
cfg = json.load(open(sys.argv[3], encoding="utf-8"))
y.CUR[0] = ch
r = y.proxy("GET", "/youtube/v3/channels", params=[("part", "brandingSettings", "query"), ("id", cid, "query")])
items = (r.get("data") or {}).get("items") or []
if not items:
    sys.exit(f"channel not found: {r.get('status')} {str(r.get('data'))[:300]}")
bs = items[0]["brandingSettings"]
bs.setdefault("channel", {}).update(cfg)
r = y.proxy("PUT", "/youtube/v3/channels", params=[("part", "brandingSettings", "query")], body={"id": cid, "brandingSettings": bs})
print("status", r.get("status"), json.dumps((r.get("data") or {}).get("brandingSettings", r.get("data")), ensure_ascii=False)[:600])
if r.get("status") != 200:
    sys.exit(1)
