#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against.
# It downloads the authors' repository and any model the README points to. It installs nothing and runs nothing from it.
set -eu

NAME="adsorb-agent"
REPO_URL="https://github.com/hoon-ock/CatalystAIgent.git"
COMMIT="5629756f56e7adb9ee06441240cdd13f873ac2b1"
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
