#!/usr/bin/env bash
# CO on fcc(111) surfaces of eight metals: build the slab, enumerate sites, relax at each, rank. EMT where it covers the metal, MACE-MP-0 for all.
set -uo pipefail; source "$(dirname "$0")/_env.sh"
AD="$K"/catalyst-adsorption/scripts/adsorb.py; mkdir -p "$OUT"/adsorption
for m in Cu Ag Au Ni Pd Pt Rh Ir; do
  "$PY" "$AD" slab "$m" --facet fcc111 --size 3 3 4 --vacuum 10 --out "$W"/"$m".cif > /dev/null
  case "$m" in Rh|Ir) ;; *) "$PY" "$AD" energy "$W/$m.cif" CO --calc emt --out "$W/runs_${m}_emt" --fmax 0.05 > "$OUT/adsorption/${m}_emt.json" 2> /dev/null;; esac
  "$PY" "$AD" energy "$W/$m.cif" CO --calc mace-mp --out "$W/runs_${m}_mace" --fmax 0.05 > "$OUT/adsorption/${m}_mace-mp.json" 2> "$W/err_$m.txt" || echo "failed $m" >&2
done
"$PY" "$R"/tools/summarize_adsorption.py "$OUT"/adsorption > "$OUT"/adsorption_summary.csv; cat "$OUT"/adsorption_summary.csv

"$PY" "$R"/tools/scrub_paths.py "$OUT" "$W"   # recorded results never name this machine's paths
