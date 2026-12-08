#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against,
# plus the public model files and data the tool's README points to. It installs no packages
# and runs nothing from the tool.
#
# Options:
#   --no-weights   skip the model downloads
#   --with-data    also download the datasets (can be large)
set -eu

NAME="multi-view"
REPO_URL="https://github.com/hoon-ock/multi-view.git"
COMMIT="8a74f97266058823fc5939d6cd0d1709ee6b6085"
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

if [ "$DATA" = 1 ]; then
  echo "Downloading oc20_cif_train.pkl.gz (299 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736889" "$DEST/data/figshare/oc20_cif_train.pkl.gz"
  echo "Downloading oc20dense_full.pkl (7 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736856" "$DEST/data/figshare/oc20dense_full.pkl"
  echo "Downloading oc20dense_cif_train.pkl.gz (14 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736865" "$DEST/data/figshare/oc20dense_cif_train.pkl.gz"
  echo "Downloading oc20_cif_val.pkl.gz (223 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736886" "$DEST/data/figshare/oc20_cif_val.pkl.gz"
  echo "Downloading checkpoint.zip (3037 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736898" "$DEST/data/figshare/checkpoint.zip"
  echo "Downloading oc20dense_test_gnoc.pkl (2 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736859" "$DEST/data/figshare/oc20dense_test_gnoc.pkl"
  echo "Downloading oc20dense_train.pkl (101 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736880" "$DEST/data/figshare/oc20dense_train.pkl"
  echo "Downloading oc20dense_val.pkl (59 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736877" "$DEST/data/figshare/oc20dense_val.pkl"
  echo "Downloading oc20dense_test_scn.pkl (2 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736868" "$DEST/data/figshare/oc20dense_test_scn.pkl"
  echo "Downloading oc20_train.pkl (3026 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736901" "$DEST/data/figshare/oc20_train.pkl"
  echo "Downloading oc20_val.pkl (158 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736883" "$DEST/data/figshare/oc20_val.pkl"
  echo "Downloading oc20dense_test_escn.pkl (2 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736871" "$DEST/data/figshare/oc20dense_test_escn.pkl"
  echo "Downloading config.yaml (0 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736874" "$DEST/data/figshare/config.yaml"
  echo "Downloading ckpt.pt (2446 MB) from figshare (doi 10.6084/m9.figshare.27208356.v2)" >&2
  fetch "https://ndownloader.figshare.com/files/49736892" "$DEST/data/figshare/ckpt.pt"
fi

echo "$DEST"
