"""Send all checked visuals of an episode to Telegram as numbered contact sheets (so the owner can look)."""
import glob, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ep = sys.argv[1] if len(sys.argv) > 1 else "ep01"
files = sorted(glob.glob(f"long/assets/{ep}/b*.*"))
TG, CHAT = os.environ["TELEGRAM_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
except Exception:
    font = ImageFont.load_default()
thumbs = []
for f in files:
    if f.endswith(".mp4"):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", f, "-frames:v", "1", "/tmp/fr.jpg"], check=False)
        src = "/tmp/fr.jpg"
    else:
        src = f
    try:
        im = Image.open(src).convert("RGB").resize((480, 270))
    except Exception:
        continue
    d = ImageDraw.Draw(im); tag = os.path.basename(f).split(".")[0] + (" video" if f.endswith(".mp4") else "")
    d.rectangle([0, 0, 200, 46], fill=(0, 0, 0)); d.text((8, 5), tag, fill=(255, 220, 90), font=font)
    thumbs.append(im)
for k in range(0, len(thumbs), 12):
    part = thumbs[k:k + 12]; rows = (len(part) + 2) // 3
    sheet = Image.new("RGB", (480 * 3, 270 * rows), (0, 0, 0))
    for i, im in enumerate(part):
        sheet.paste(im, ((i % 3) * 480, (i // 3) * 270))
    p = f"/tmp/sheet{k}.jpg"; sheet.save(p, quality=85)
    subprocess.run(["curl", "-s", "-o", "/dev/null", f"https://api.telegram.org/bot{TG}/sendPhoto",
                    "--form-string", f"chat_id={CHAT}",
                    "--form-string", f"caption=Seerah {ep}: checked visuals {k+1}-{k+len(part)} of {len(files)} (number = jumla). Ghalat ho to number batayein.",
                    "-F", f"photo=@{p}"], check=False)
print("sent", len(thumbs))
