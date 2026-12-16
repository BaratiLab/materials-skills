#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against.
# It installs no packages and runs nothing from the tool.
set -eu

NAME="transpolymer"
REPO_URL="https://github.com/ChangwenXu98/TransPolymer.git"
COMMIT="8399d4816ce772b64deba34f4455d91d9a764b2a"
DEST="${MATERIALS_SKILLS_HOME:-$HOME/.cache/materials-skills}/$NAME"

for arg in "$@"; do
  case "$arg" in
    --no-weights) ;;  # no model downloads for this tool
    --with-data) ;;  # no dataset downloads for this tool
    *) echo "unknown option: $arg (use --no-weights or --with-data)" >&2; exit 2 ;;
  esac
done

command -v git >/dev/null 2>&1 || { echo "git is required" >&2; exit 1; }

# This repository keeps its model and data in Git LFS; without git-lfs they would be pointer files.
if ! git lfs version >/dev/null 2>&1; then
  echo "git-lfs is required: this repository keeps its model and data in Git LFS. Install it (https://git-lfs.com) and run this script again." >&2
  exit 1
fi

if [ ! -d "$DEST/.git" ]; then
  mkdir -p "$(dirname "$DEST")"
  git clone --quiet "$REPO_URL" "$DEST"
fi

if ! git -C "$DEST" cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
  git -C "$DEST" fetch --quiet origin
fi
git -C "$DEST" -c advice.detachedHead=false checkout --quiet "$COMMIT"

git -C "$DEST" lfs install --local >/dev/null
git -C "$DEST" lfs pull

echo "$DEST"
