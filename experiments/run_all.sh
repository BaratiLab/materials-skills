#!/usr/bin/env bash
# Re-run every experiment in order (about 30 minutes, most of it MACE-MP-0 adsorption and LAMMPS). PY must point at a python with the packages in experiments/README.md.
set -euo pipefail; cd "$(dirname "$0")"
for s in [0-9][0-9]_*.sh; do echo "== $s"; bash "$s" > /dev/null; done; echo done
