#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against,
# plus the public model files and data the tool's README points to. It installs no packages
# and runs nothing from the tool.
#
# Options:
#   --no-weights   skip the model downloads
set -eu

NAME="mofgpt"
REPO_URL="https://github.com/srivathsanb14/MOFGPT.git"
COMMIT="1d2cf6080ca4a2b25d3bb6c862ccc4a457aa04bc"
DEST="${MATERIALS_SKILLS_HOME:-$HOME/.cache/materials-skills}/$NAME"

WEIGHTS=1
for arg in "$@"; do
  case "$arg" in
    --no-weights) WEIGHTS=0 ;;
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

# fetch URL DEST_FILE: download one file unless it is already there.
fetch() {
  [ -s "$2" ] && return 0
  mkdir -p "$(dirname "$2")"
  curl -fL --retry 3 -C - -o "$2.part" "$1" && mv "$2.part" "$2"
}

if [ "$WEIGHTS" = 1 ]; then
  echo "Downloading the pretrained MOFGPT model (382 MB) from Hugging Face (srivathsanb14/MOFGPT, revision 1a6503d)" >&2
  fetch "https://huggingface.co/srivathsanb14/MOFGPT/resolve/1a6503d47f617d6e223d7073172d9968a441f657/mof_gpt_pretrain_best.pt" "$DEST/saved_models/MOFGPT/mof_gpt_pretrain_best.pt"
fi

echo "$DEST"
