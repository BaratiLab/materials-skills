#!/usr/bin/env bash
# Pore geometry of three experimental MOF-5 CIFs (COD) with mof-design, and size sieving of carved graphene pores with membrane-nanopore.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
MF="$K"/mof-design/scripts/mof.py; CR="$K"/crystal-structure-tools/scripts/crystal.py; MB="$K"/membrane-nanopore/scripts/membrane.py; mkdir -p "$OUT"/mof "$OUT"/membrane
for f in "$K"/mof-design/tests/data/*.cif; do n=$(basename "$f" .cif)
  "$PY" "$MF" analyze "$f" > "$OUT/mof/${n}_analyze.json"; "$PY" "$CR" validate "$f" > "$OUT/mof/${n}_validate.json" || true; done
# grid convergence: the PLD and LCD depend on the grid spacing, so show how much
for s in 0.8 0.4 0.2; do "$PY" "$MF" pores "$K"/mof-design/tests/data/MOF-5_COD1516287.cif --spacing "$s" > "$OUT"/mof/MOF-5_COD1516287_spacing_"$s".json; done
# graphene pores of increasing carve radius and which hydrated ions each lets through
for r in 2.0 2.5 3.0 3.5 4.0 5.0; do
  "$PY" "$MB" pore --material graphene --size "$r" --out "$W"/pore_"$r".xyz > "$OUT"/membrane/pore_"$r".json
  d=$("$PY" -c "import json,sys; print(json.load(open('$OUT/membrane/pore_$r.json'))['effective_diameter_A'])")
  "$PY" "$MB" sieve --diameter "$d" --ions Li+ Na+ K+ Cs+ Mg2+ Ca2+ Cl- > "$OUT"/membrane/sieve_"$r".json
done
ls "$OUT"/mof "$OUT"/membrane

"$PY" "$R"/tools/scrub_paths.py "$OUT" "$W"   # recorded results never name this machine's paths
