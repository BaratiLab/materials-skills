#!/usr/bin/env bash
# EMT molecular dynamics of a 256-atom fcc copper cell, analysed with mlff-md-stability: stability at 300 K and 2500 K, NVE energy drift,
# radial distribution function difference and force smoothness. Needs: ase, numpy.  About 3 minutes.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
MD="$K"/mlff-md-stability/scripts/mlffmd.py; CR="$K"/crystal-structure-tools/scripts/crystal.py
mkdir -p "$OUT"/mlff "$W"/mlff
"$PY" "$R"/experiments/emt_md.py traj "$OUT"/mlff/t300.npz --T 300 --steps 4000 &
"$PY" "$R"/experiments/emt_md.py traj "$OUT"/mlff/t2500.npz --T 2500 --steps 4000 &
"$PY" "$R"/experiments/emt_md.py nve "$OUT"/mlff/nve.csv --T 300 --steps 4000 &
wait
"$PY" "$CR" proto fcc Cu --a 3.61 --out "$W"/mlff/Cu.cif > /dev/null
"$PY" -W ignore "$MD" stability "$OUT"/mlff/t300.npz --dt-fs 80 > "$OUT"/mlff/stability_300K.json
"$PY" -W ignore "$MD" stability "$OUT"/mlff/t2500.npz --dt-fs 80 > "$OUT"/mlff/stability_2500K.json
"$PY" -W ignore "$MD" drift "$OUT"/mlff/nve.csv --time t_ps --energy etot_eV --atoms 256 > "$OUT"/mlff/drift.json
"$PY" -W ignore "$MD" rdf "$OUT"/mlff/t300.npz "$OUT"/mlff/t2500.npz --rmax 6 > "$OUT"/mlff/rdf.json
"$PY" -W ignore "$MD" smoothness "$W"/mlff/Cu.cif --calc emt > "$OUT"/mlff/smoothness.json
cat "$OUT"/mlff/stability_*.json "$OUT"/mlff/drift.json
