#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against,
# plus the public model files and data the tool's README points to. It installs no packages
# and runs nothing from the tool.
#
# Options:
#   --no-weights   skip the model downloads
#   --with-data    also download the datasets (can be large)
set -eu

NAME="matsci-llm-agents"
REPO_URL="https://github.com/cakshat/MatSci-LLM-Agents.git"
COMMIT="cb43dcc234cd69f26d4aabaffc118c9ed09fdf9c"
DEST="${MATERIALS_SKILLS_HOME:-$HOME/.cache/materials-skills}/$NAME"

WEIGHTS=1
DATA=0
for arg in "$@"; do
  case "$arg" in
    --no-weights) WEIGHTS=0 ;;
    --with-data) DATA=1 ;;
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

STAMPS="$DEST/.materials-skills"

# fetch URL DEST_FILE: download one file unless it is already there.
fetch() {
  [ -s "$2" ] && return 0
  mkdir -p "$(dirname "$2")"
  curl -fL --retry 3 -C - -o "$2.part" "$1" && mv "$2.part" "$2"
}

# unpack KIND URL DEST_DIR ID: download an archive, extract it into DEST_DIR, and remember it was done.
unpack() {
  [ -f "$STAMPS/$4" ] && return 0
  mkdir -p "$DEST/$3" "$STAMPS"
  curl -fL --retry 3 -o "$STAMPS/$4.download" "$2"
  case "$1" in
    tar) tar xzf "$STAMPS/$4.download" -C "$DEST/$3" ;;
    zip) command -v unzip >/dev/null 2>&1 || { echo "unzip is required" >&2; exit 1; }
         unzip -q -o "$STAMPS/$4.download" -d "$DEST/$3" ;;
  esac
  rm -f "$STAMPS/$4.download"
  : > "$STAMPS/$4"
}

if [ "$WEIGHTS" = 1 ]; then
  echo "Downloading the CrystaLLM v1 small model (285 MB) from Zenodo (record 10642388)" >&2
  unpack tar "https://zenodo.org/api/records/10642388/files/crystallm_v1_small.tar.gz/content" "crystallm" "crystallm_v1_small"
fi

echo "$DEST"
