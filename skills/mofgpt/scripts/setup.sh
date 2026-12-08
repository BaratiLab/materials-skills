#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against.
# It downloads the authors' repository and any model the README points to. It installs nothing and runs nothing from it.
set -eu

NAME="mofgpt"
REPO_URL="https://github.com/srivathsanb14/MOFGPT.git"
COMMIT="1d2cf6080ca4a2b25d3bb6c862ccc4a457aa04bc"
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
  F="$DEST/saved_models/MOFGPT/mof_gpt_pretrain_best.pt"
  if [ ! -s "$F" ]; then
    echo "Downloading the pretrained MOFGPT model (382 MB) from Hugging Face (srivathsanb14/MOFGPT, revision 1a6503d)" >&2
    mkdir -p "$(dirname "$F")"
    curl -fL --retry 3 -C - -o "$F.part" "https://huggingface.co/srivathsanb14/MOFGPT/resolve/1a6503d47f617d6e223d7073172d9968a441f657/mof_gpt_pretrain_best.pt" && mv "$F.part" "$F"
  fi
fi

echo "$DEST"
