#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against.
# It downloads the authors' repository and any model the README points to. It installs nothing and runs nothing from it.
set -eu

NAME="matsci-llm-agents"
REPO_URL="https://github.com/cakshat/MatSci-LLM-Agents.git"
COMMIT="cb43dcc234cd69f26d4aabaffc118c9ed09fdf9c"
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

# Public model files named in the README. Pass --no-weights to skip them.
if [ "${1:-}" != "--no-weights" ]; then
  if [ ! -f "$DEST/crystallm/crystallm_v1_small/ckpt.pt" ]; then
    echo "Downloading the CrystaLLM v1 small model (285 MB) from Zenodo (record 10642388)" >&2
    mkdir -p "$DEST/crystallm"
    curl -fL --retry 3 -o "$DEST/crystallm/.download.tgz" "https://zenodo.org/api/records/10642388/files/crystallm_v1_small.tar.gz/content"
    tar xzf "$DEST/crystallm/.download.tgz" -C "$DEST/crystallm"
    rm -f "$DEST/crystallm/.download.tgz"
  fi
fi

echo "$DEST"
