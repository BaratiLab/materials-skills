#!/usr/bin/env bash
# Physics references from the new skills: a Cahn-Hilliard quench and its coarsening exponent (phase-field), a nonlinear Poisson-Boltzmann profile in a charged slit against
# Gouy-Chapman (ion-nanoconfinement). About 15 s.
set -euo pipefail; source "$(dirname "$0")/_env.sh"; cd "$W"   # outputs name files relative to the work folder
P="$OUT/physics"; mkdir -p "$P"; PH="$K/phase-field/scripts/phase.py"
"$PY" "$PH" spinodal --c0 0 > "$P/phase_spinodal.json"
"$PY" "$PH" simulate --n 192 --c0 0 --steps 20000 --dt 0.05 --snap 500 --seed 0 --out ch.npz > "$P/phase_simulate.json"
for s in 0.2 0.4; do "$PY" "$PH" coarsen ch.npz --from $s > "$P/phase_coarsen_from_$s.json"; done
"$PY" "$R/tools/export_field.py" ch.npz "$P/phase_fields.npz"          # three snapshots as float16 for the figure (glue only)
IO="$K/ion-nanoconfinement/scripts/ions.py"
"$PY" "$IO" debye --conc 0.5 > "$P/ions_debye.json"
( cd "$P" && "$PY" "$IO" pb --conc 0.5 --sigma -0.05 --width 3 --out ions_pb.csv > ions_pb.json )
grep -h -E '"alpha"|consistent|wall_potential|gouy' "$P"/phase_coarsen_from_*.json "$P/ions_pb.json"
