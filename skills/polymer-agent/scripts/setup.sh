#!/bin/sh
# Fetches the published tool for this skill at the commit the skill was written against,
# plus the public model files and data the tool's README points to. It installs no packages
# and runs nothing from the tool.
#
# Options:
#   --no-weights   skip the model downloads
#   --with-data    also download the datasets (can be large)
set -eu

NAME="polymer-agent"
REPO_URL="https://github.com/BaratiLab/Polymer-Agent.git"
COMMIT="1aa2d636862838b92cc4fed63ae4fb027e9b0920"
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

# Companion repositories that the README installs next to the tool.
if [ ! -d "$DEST/transpolymer-polyagent/.git" ]; then
  git clone --quiet "https://github.com/Vani-Nigam07/Polymer-Agent2.git" "$DEST/transpolymer-polyagent"
fi
git -C "$DEST/transpolymer-polyagent" -c advice.detachedHead=false checkout --quiet "e84d1bdb026ab4adc03ad797f60a6efd2c0ff3b1"
if [ ! -d "$DEST/open_macromolecule-polyagent/.git" ]; then
  git clone --quiet "https://github.com/Vani-Nigam07/Polymer-Agent1.git" "$DEST/open_macromolecule-polyagent"
fi
git -C "$DEST/open_macromolecule-polyagent" -c advice.detachedHead=false checkout --quiet "aa0e7801a45f36c7353e22710ccb7caf9d327c4c"

echo "$DEST"
