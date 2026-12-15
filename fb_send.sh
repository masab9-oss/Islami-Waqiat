#!/usr/bin/env bash
# fb_send.sh <video.mp4> <caption_file> [title]
# Posts the SAME video to the Facebook page.
#  - PAGE_TOKEN + PAGE_ID present here -> post directly (fb_post.py)
#  - else NEWSPULSE_DEPLOY_KEY present -> hand over to newspulse (has the page token)
#  - else fb_post.py sends a Telegram warning and skips
set -euo pipefail
V="$1"; CAP="$2"; TITLE="${3:-}"
HERE="$(cd "$(dirname "$0")" && pwd)"
# 15 Dec 2026: naya page "Islamic Waqiat" Composio ke zariye (purana page block, newspulse token purane page ka)
if [ -n "${COMPOSIO_API_KEY:-}" ]; then
  exec python3 "$HERE/fb_composio.py" "$V" "$CAP" "$TITLE"
fi
if [ -n "${PAGE_TOKEN:-}" ] && [ -n "${PAGE_ID:-}" ] || [ -z "${NEWSPULSE_DEPLOY_KEY:-}" ]; then
  exec python3 "$HERE/fb_post.py" "$V" "$CAP" "$TITLE"
fi
W="$(mktemp -d)"; mkdir -p "$W/q" "$W/.github/workflows"
split -b 90M -d "$V" "$W/q/video.part"
cp "$CAP" "$W/caption.txt"; printf '%s' "$TITLE" > "$W/title.txt"
cp "$HERE/fb_post.py" "$W/"; cp "$HERE/fbqueue/fbqueue.yml" "$W/.github/workflows/"
KEY="$(mktemp)"; printf '%s\n' "$NEWSPULSE_DEPLOY_KEY" > "$KEY"; chmod 600 "$KEY"
cd "$W" && git init -q -b fbqueue && git add -A
git -c user.name=islami-bot -c user.email=41898282+github-actions[bot]@users.noreply.github.com commit -qm "FB: ${TITLE:-$(head -1 caption.txt)}"
GIT_SSH_COMMAND="ssh -i $KEY -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new" \
  git push -qf git@github.com:masab9-oss/newspulse.git fbqueue
rm -f "$KEY"
echo "handed over to newspulse fbqueue"
