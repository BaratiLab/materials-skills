#!/usr/bin/env bash
# A real adsorption-energy table: five adsorbates on three facets of seven metals, every site relaxed with EMT by catalyst-adsorption.
# adsorption-energy-ml reads the result. EMT energies are a model, not DFT.
set -uo pipefail; source "$(dirname "$0")/_env.sh"
AD="$K"/catalyst-adsorption/scripts/adsorb.py; mkdir -p "$W"/ds "$W"/json
for m in Cu Ag Au Ni Pd Pt Al; do for facet in fcc111 fcc100 fcc110; do
  "$PY" "$AD" slab "$m" --facet $facet --size 3 3 4 --vacuum 10 --out "$W/ds/${m}_$facet.cif" > /dev/null
  for ads in CO H O N C; do
    "$PY" "$AD" energy "$W/ds/${m}_$facet.cif" $ads --calc emt --out "$W/ds/runs_${m}_${facet}_$ads" --fmax 0.05 > "$W/json/${m}_${facet}_$ads.json" 2> /dev/null || echo "failed $m $facet $ads" >&2
  done; done; done
"$PY" "$R"/tools/make_adsorption_table.py "$W"/json > "$OUT"/adsorption_table.csv
wc -l "$OUT"/adsorption_table.csv
"$PY" "$R"/tools/scrub_paths.py "$OUT" "$W"   # recorded results never name this machine's paths
