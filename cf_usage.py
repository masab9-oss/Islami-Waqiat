"""Read-only: which models used Cloudflare's free allowance, per hour (needs the token's Account Analytics read right)."""
import json, os, urllib.request, urllib.error
A, T = os.environ["CF_ACCOUNT_ID"].strip(), os.environ["CF_TOKEN"].strip()
q = """query($a:String!,$s:Time!,$e:Time!){viewer{accounts(filter:{accountTag:$a}){aiInferenceAdaptiveGroups(limit:500,
filter:{datetime_geq:$s,datetime_leq:$e}){count sum{totalNeurons totalInputTokens totalOutputTokens} dimensions{modelId datetimeHour}}}}}"""
for d in ("2026-12-21", "2026-12-22", "2026-12-23"):
    body = json.dumps({"query": q, "variables": {"a": A, "s": d + "T00:00:00Z", "e": d + "T23:59:59Z"}}).encode()
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=body,
            headers={"Authorization": "Bearer " + T, "Content-Type": "application/json"}), timeout=60).read())
    except urllib.error.HTTPError as e:
        print("USE", d, e.code, e.read()[:300]); continue
    if r.get("errors"):
        print("USE", d, str(r["errors"])[:300].replace(A, "ACC")); continue
    for g in sorted(r["data"]["viewer"]["accounts"][0]["aiInferenceAdaptiveGroups"], key=lambda g: g["dimensions"]["datetimeHour"]):
        print("USE", g["dimensions"]["datetimeHour"], g["dimensions"]["modelId"], g["count"], g["sum"])
