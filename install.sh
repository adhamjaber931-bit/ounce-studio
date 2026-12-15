#!/usr/bin/env bash
# Install Ounce skills as User Skills (~/.claude/skills) in the current cloud session.
# Never overwrites an existing skill with a different source: it skips and reports it.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
DEST="${HOME}/.claude/skills"
mkdir -p "$DEST" "${HOME}/.claude/ounce"
cp "$ROOT/CHANNEL_PROFILE.md" "${HOME}/.claude/ounce/CHANNEL_PROFILE.md"
cp "$ROOT/third_party/LICENSE-youtube-agent-pro.txt" "${HOME}/.claude/ounce/"
for src in "$ROOT"/.claude/skills/*/; do
  name="$(basename "$src")"
  if [ -e "$DEST/$name" ] && ! diff -rq "$src" "$DEST/$name" >/dev/null 2>&1; then
    if [ -f "$DEST/$name/.ounce-studio" ]; then rm -rf "${DEST:?}/$name"; else echo "skip (exists, not ours): $name"; continue; fi
  fi
  cp -r "$src" "$DEST/$name"; touch "$DEST/$name/.ounce-studio"; echo "installed: $name"
done
