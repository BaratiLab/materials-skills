#!/usr/bin/env bash
# Stability and choice: the Cu-Au hull from EMT energies with phase-stability, then the alloy screen ranked with candidate-selection.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
CR="$K"/crystal-structure-tools/scripts/crystal.py; RX="$K"/mlip-relaxation/scripts/relax.py; PS="$K"/phase-stability/scripts/stability.py; CS="$K"/candidate-selection/scripts/select_batch.py
mkdir -p "$OUT"/stability "$OUT"/selection
# One calculator (EMT) for every phase. The competing phases are the two fcc metals and the other candidates, so B2 CuAu is judged against all of them; the two fluorite-type compositions are open structures and should be unstable.
echo "formula,energy_per_atom_eV" > "$OUT"/stability/cu_au_phases.csv
for spec in "Cu fcc 3.61 Cu" "Au fcc 4.08 Au" "CuAu cscl 3.05 Cu Au" "CuAu2 fluorite 6.0 Cu Au" "Cu2Au fluorite 5.6 Au Cu"; do set -- $spec; name=$1; proto=$2; a=$3; shift 3
  "$PY" "$CR" proto "$proto" "$@" --a "$a" --out "$W/$name.cif"
  "$PY" "$RX" relax "$W/$name.cif" --calc emt --out "$W/${name}_relaxed.cif" > "$W/${name}_relax.json"
  e=$("$PY" -c "import json; print(json.load(open('$W/${name}_relax.json'))['after']['energy_per_atom_eV'])")
  echo "$name,$e" >> "$OUT"/stability/cu_au_phases.csv
done
"$PY" "$PS" formation "$OUT"/stability/cu_au_phases.csv > "$OUT"/stability/cu_au_formation.json
"$PY" "$PS" hull "$OUT"/stability/cu_au_phases.csv --candidates CuAu,CuAu2,Cu2Au --tol 0.05 --out "$OUT"/stability/cu_au_hull.csv > "$OUT"/stability/cu_au_hull.json
# Rank the single-solid-solution alloys on mixing entropy (more is better) against size mismatch (less is better), then pick the five highest-entropy alloys that are not near-copies of each other (distance in vec, delta_pct, dX)
"$PY" "$CS" pareto "$OUT"/alloy/enum_ss.csv --id composition --max dS_mix_R --min delta_pct --out "$OUT"/selection/alloy_pareto.csv > "$OUT"/selection/alloy_pareto.json
"$PY" "$CS" pick "$OUT"/alloy/enum_ss.csv --id composition --max dS_mix_R --k 5 --features vec,delta_pct,dX --min-dist 0.15 --out "$OUT"/selection/alloy_batch.csv > "$OUT"/selection/alloy_batch.json
cat "$OUT"/stability/cu_au_hull.json "$OUT"/selection/alloy_batch.json | head -60
"$PY" "$R"/tools/scrub_paths.py "$OUT" "$W"   # recorded results never name this machine's paths
