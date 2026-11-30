"""Send every checked visual of an episode to Telegram one by one, grouped in albums of 10,
plus one zip 'folder' with all of them. Video clips are sent as a still frame."""
import glob, json, os, subprocess, sys, zipfile
from PIL import Image
ep = sys.argv[1] if len(sys.argv) > 1 else "ep01"
files = sorted(glob.glob(f"long/assets/{ep}/b*.*"))
TG, CHAT = os.environ["TELEGRAM_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
os.makedirs("/tmp/v", exist_ok=True)
pics = []
for f in files:
    name = os.path.basename(f).split(".")[0]
    out = f"/tmp/v/{name}.jpg"
    if f.endswith(".mp4"):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", f, "-frames:v", "1", out], check=False)
    else:
        Image.open(f).convert("RGB").save(out, quality=88)
    if os.path.exists(out):
        pics.append((name + (" (video)" if f.endswith(".mp4") else ""), out))
for k in range(0, len(pics), 10):
    group = pics[k:k + 10]
    media = [{"type": "photo", "media": f"attach://p{i}", "caption": name} for i, (name, _) in enumerate(group)]
    args = ["curl", "-s", "-o", "/dev/null", f"https://api.telegram.org/bot{TG}/sendMediaGroup",
            "--form-string", f"chat_id={CHAT}", "--form-string", "media=" + json.dumps(media)]
    for i, (_, p) in enumerate(group):
        args += ["-F", f"p{i}=@{p}"]
    subprocess.run(args, check=False)
z = f"/tmp/{ep}_visuals.zip"
with zipfile.ZipFile(z, "w") as zf:
    for name, p in pics:
        zf.write(p, os.path.basename(p))
subprocess.run(["curl", "-s", "-o", "/dev/null", f"https://api.telegram.org/bot{TG}/sendDocument", "--form-string", f"chat_id={CHAT}",
                "--form-string", f"caption=Seerah {ep}: {len(pics)} checked visuals (folder). Number = jumla. Ghalat ho to number batayein.",
                "-F", f"document=@{z}"], check=False)
print("sent", len(pics))
