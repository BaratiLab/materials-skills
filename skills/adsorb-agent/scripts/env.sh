#!/bin/sh
# Builds an isolated environment for Adsorb-Agent on Linux x86_64 with an NVIDIA GPU.
# Run setup.sh first. The requirements and the environment are written next to the clone.
#
# Options:
#   --resolve-only   only check that the packages resolve for Linux (works on any OS, installs nothing)
#   --dry-run        print what would be done
#
# ADSORB_TORCH_BACKEND=cpu installs CPU builds and skips the GPU test. It is for checking the
# installation; the tool itself needs a GPU.
set -eu

SKILL_SCRIPTS=$(cd "$(dirname "$0")" && pwd)
BASE="${MATERIALS_SKILLS_HOME:-$HOME/.cache/materials-skills}"
SRC="$BASE/adsorb-agent"
ENV_DIR="$BASE/adsorb-agent-env"
PYTHON_VERSION=3.10
TORCH_BACKEND="${ADSORB_TORCH_BACKEND:-cu124}"
PYG_INDEX="https://data.pyg.org/whl/torch-2.6.0+${TORCH_BACKEND}.html"
FORK_URL="https://github.com/hoon-ock/fairchem-forked.git"
FORK_COMMIT="94e4a7f9c3fd932a8adfb73e7c47158b63f44fe9"

MODE=install
for arg in "$@"; do
  case "$arg" in
    --resolve-only) MODE=resolve ;;
    --dry-run) MODE=dry ;;
    *) echo "unknown option: $arg (use --resolve-only or --dry-run)" >&2; exit 2 ;;
  esac
done

[ -f "$SRC/requirements.txt" ] || { echo "run setup.sh first: $SRC/requirements.txt is missing" >&2; exit 1; }

if [ "$MODE" = dry ]; then
  echo "Python $PYTHON_VERSION, torch 2.6.0 ($TORCH_BACKEND), environment in $ENV_DIR"
  echo "Requirements: $SRC/requirements.txt with the CUDA tag changed to $TORCH_BACKEND, plus langchain-deepseek and requests"
  echo "fairchem-forked at $FORK_COMMIT into $SRC/fairchem-forked (about 200 MB)"
  exit 0
fi

command -v uv >/dev/null 2>&1 || { echo "uv is required: https://docs.astral.sh/uv/" >&2; exit 1; }

if [ "$MODE" = install ]; then
  [ "$(uname -s)-$(uname -m)" = "Linux-x86_64" ] || { echo "Adsorb-Agent needs Linux x86_64; this is $(uname -s) $(uname -m). Use --resolve-only here." >&2; exit 1; }
  [ "$TORCH_BACKEND" = cpu ] || command -v nvidia-smi >/dev/null 2>&1 || { echo "No NVIDIA driver found (nvidia-smi). Adsorb-Agent relaxes structures on a GPU." >&2; exit 1; }
fi

mkdir -p "$ENV_DIR"
# Requirements for torch 2.6.0 on CUDA 12.4.
{ sed "s/+pt26cu121/+pt26${TORCH_BACKEND}/" "$SRC/requirements.txt"; printf '\nlangchain-deepseek<0.2\nrequests==2.32.0\n'; } > "$ENV_DIR/requirements.txt"

if [ "$MODE" = resolve ]; then
  uv pip compile "$ENV_DIR/requirements.txt" --quiet --python-platform x86_64-manylinux_2_28 \
    --python-version "$PYTHON_VERSION" --torch-backend "$TORCH_BACKEND" -f "$PYG_INDEX" -o "$ENV_DIR/resolved.txt"
  echo "Resolved $(grep -c '==' "$ENV_DIR/resolved.txt") packages for Linux x86_64: $ENV_DIR/resolved.txt"
  exit 0
fi

uv venv --python "$PYTHON_VERSION" "$ENV_DIR/venv"
VIRTUAL_ENV="$ENV_DIR/venv" uv pip install -r "$ENV_DIR/requirements.txt" --torch-backend "$TORCH_BACKEND" -f "$PYG_INDEX"

if [ ! -d "$SRC/fairchem-forked/.git" ]; then
  git clone --quiet "$FORK_URL" "$SRC/fairchem-forked"
fi
git -C "$SRC/fairchem-forked" -c advice.detachedHead=false checkout --quiet "$FORK_COMMIT"

# The keys are read from the environment.
cat > "$ENV_DIR/activate.sh" <<ACT
. "$ENV_DIR/venv/bin/activate"
export PYTHONPATH="$SKILL_SCRIPTS/shims\${PYTHONPATH:+:\$PYTHONPATH}"
ACT

echo "Done. Next: . \"$ENV_DIR/activate.sh\" && python \"$SKILL_SCRIPTS/check.py\""
