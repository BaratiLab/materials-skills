#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against.
# It downloads the authors' repository and any model the README points to. It installs nothing and runs nothing from it.
set -eu

NAME="molclr"
REPO_URL="https://github.com/yuyangw/MolCLR.git"
COMMIT="3d3bc1912be27b0c97435fd9134f4d4c73d4c5ab"
DEST="${MATERIALS_SKILLS_HOME:-$HOME/.cache/materials-skills}/$NAME"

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
