#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against,
# plus the public model files and data the tool's README points to. It installs no packages
# and runs nothing from the tool.
#
# Options:
#   --no-weights   skip the model downloads
#   --with-data    also download the datasets (can be large)
set -eu

NAME="gpt-molberta"
REPO_URL="https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa.git"
COMMIT="12908fe87d879f7e85d08d8a5b8aa6dd49fea704"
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
  echo "Downloading the pretrained RoBERTa model (328 MB) from Google Drive (link in the README)" >&2
  fetch "https://drive.usercontent.google.com/download?id=1_vKE6Rb9A7PU0PVTu3u1XlaqoPXsp9sJ&export=download&confirm=t" "$DEST/roberta/pytorch_model.bin"
  echo "Downloading the pretrained BERT model (328 MB) from Google Drive (link in the README)" >&2
  fetch "https://drive.usercontent.google.com/download?id=1b39vo6OZIa76VacZL50oT7mbO6Yue6l6&export=download&confirm=t" "$DEST/bert/pytorch_model.bin"
fi

if [ "$DATA" = 1 ]; then
  echo "Downloading the text-description datasets (unzipped in the repository root, as the README says) (100 MB) from Google Drive (link in the README)" >&2
  unpack zip "https://drive.usercontent.google.com/download?id=1ECiSlUT8yvJBSErjR9f_dLV_2r6PxCQe&export=download&confirm=t" "." "datasets"
fi

echo "$DEST"
