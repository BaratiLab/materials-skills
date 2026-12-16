#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against.
# It installs no packages and runs nothing from the tool.
set -eu

NAME="pretrain-roost"
REPO_URL="https://github.com/hongshuh/PretrainRoost.git"
COMMIT="07b4581a2e56d8a8fff807b9ea97689afd3ee522"
DEST="${MATERIALS_SKILLS_HOME:-$HOME/.cache/materials-skills}/$NAME"

for arg in "$@"; do
  case "$arg" in
    --no-weights) ;;  # no model downloads for this tool
    --with-data) ;;  # no dataset downloads for this tool
    *) echo "unknown option: $arg (use --no-weights or --with-data)" >&2; exit 2 ;;
  esac
done

command -v git >/dev/null 2>&1 || { echo "git is required" >&2; exit 1; }

if [ ! -d "$DEST/.git" ]; then
  mkdir -p "$(dirname "$DEST")"
  git clone --quiet "$REPO_URL" "$DEST"
fi

if ! git -C "$DEST" cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
  git -C "$DEST" fetch --quiet origin
fi
git -C "$DEST" -c advice.detachedHead=false checkout --quiet "$COMMIT"

echo "$DEST"
