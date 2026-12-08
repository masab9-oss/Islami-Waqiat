"""Upload every finished Short that is not on YouTube yet (no Claude needed).

Looks at successful 'Make Video' (Islami Waqiat) and 'Hairat Facts' runs of the last 36 hours,
skips run ids in uploaded.json, uploads oldest first (max 2 per channel per run), records them.
Stops on YouTube quota (it comes back at 08:00 UTC; the next scheduled run tries again).
Prints one Telegram line per result to tg.txt.
"""
import json, os, subprocess, sys, time
from datetime import datetime, timedelta, timezone

JOBS = [("make.yml", "islami", "video"), ("facts.yml", "hairat", "facts-video")]
MAX_PER_CHANNEL = 2


def gh(*a):
    return subprocess.run(["gh", *a], check=True, text=True, capture_output=True).stdout


def main():
    done = set(json.load(open("uploaded.json")))
    since = datetime.now(timezone.utc) - timedelta(hours=36)
    lines, changed = [], False
    for wf, ch, art in JOBS:
        runs = json.loads(gh("api", f"repos/{os.environ['GH_REPO']}/actions/workflows/{wf}/runs?status=success&per_page=10"))["workflow_runs"]
        runs = [r for r in runs if r["id"] not in done
                and datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) > since]
        for r in sorted(runs, key=lambda r: r["created_at"])[:(1 if ch == "islami" else MAX_PER_CHANNEL)]:
            rid = r["id"]
            d = f"dl/{rid}"
            try:
                gh("run", "download", str(rid), "-n", art, "-D", d)
            except subprocess.CalledProcessError as e:
                print(f"run {rid}: artifact nahi mila ({e.stderr.strip()[:200]})")
                continue
            cmd = [sys.executable, "yt_upload.py", "--channel", ch, "--short",
                   "--video", f"{d}/video.mp4", "--meta", f"{d}/meta.json", "--run-id", str(rid)]
            if ch == "islami":  # Islami Shorts sirf 8:43 PM PKT (15:43 UTC) par public, ek din mein ek
                now = datetime.now(timezone.utc)
                at = now.replace(hour=15, minute=43, second=0, microsecond=0)
                if now > at - timedelta(minutes=20):
                    at += timedelta(days=1)
                cmd += ["--publish-at", at.strftime("%Y-%m-%dT%H:%M:%SZ")]
            p = subprocess.run(cmd,
                               text=True, capture_output=True, env={**os.environ, "GITHUB_OUTPUT": f"{d}/out.txt"})
            print(p.stdout[-1500:], p.stderr[-1500:])
            out = dict(l.split("=", 1) for l in open(f"{d}/out.txt").read().split() if "=" in l) if os.path.exists(f"{d}/out.txt") else {}
            name = "Islami Waqiat" if ch == "islami" else "Hairat Facts"
            if p.returncode == 0 and out.get("video_id"):
                done.add(rid); changed = True
                try:  # upload ho gayi: artifact ki jagah khali karo (GitHub storage chhota hai)
                    for a in json.loads(gh("api", f"repos/{os.environ['GH_REPO']}/actions/runs/{rid}/artifacts"))["artifacts"]:
                        if a["name"] == art:
                            gh("api", "-X", "DELETE", f"repos/{os.environ['GH_REPO']}/actions/artifacts/{a['id']}")
                except subprocess.CalledProcessError as e:
                    print("artifact delete failed:", e.stderr[:200])
                t = f"✅ {name} Short YouTube par: https://youtu.be/{out['video_id']}" + (" (8:43 PM PKT par public)" if ch == "islami" else "")
                if out.get("lang_ok") == "yes":
                    t += " (Urdu ✔)"
                elif out.get("lang_ok") == "no":
                    t += " ⚠️ language Urdu nahi lagi"
                lines.append(t)
            else:
                err = (p.stdout + p.stderr)
                if "QUOTA" in err or "quotaExceeded" in err or "quota" in err.lower():
                    lines.append(f"⏳ {name}: YouTube quota khatam, agli baari khud upload hogi.")
                    break
                lines.append(f"❌ {name} Short (run {rid}) upload nahi hui, agli baari dobara koshish hogi.")
            time.sleep(5)
    if changed:
        json.dump(sorted(done), open("uploaded.json", "w"))
    open("tg.txt", "w").write("\n".join(lines))
    print("\n".join(lines) or "Kuch naya upload karne ko nahi.")


if __name__ == "__main__":
    main()
