#!/usr/bin/env bash
# SPC/E water (512 molecules, LAMMPS, 298.15 K, 1 bar) scored with water-model-validation: density and compressibility from a 400 ps NPT
# volume series, thermal expansion from seven NPT temperatures, and diffusion from a 100 ps NVT run with the finite-size correction.
# Needs: pip install lammps mpich numpy.  The eight LAMMPS runs go in parallel; about 1.5 hours on 8 cores.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
WA="$K"/water-model-validation/scripts/water.py; LR="$R"/experiments/lammps_runs.py
mkdir -p "$OUT"/water "$W"/water
"$PY" "$LR" water-npt "$W"/water/npt &
for T in 278 288 298.15 308 318 328 338; do "$PY" "$LR" water-eos "$W"/water/eos_$T $T & done
wait
echo "T,vol" > "$W"/water/eos.csv; cat "$W"/water/eos_*/eos_*.csv | sort -t, -k1 -n >> "$W"/water/eos.csv
BOX=$(awk '/box_A/{print $2}' "$W"/water/npt/run.txt)
"$PY" "$WA" density "$W"/water/npt/npt.csv --volume vol --molecules 512 > "$OUT"/water/density.json
"$PY" "$WA" compress "$W"/water/npt/npt.csv --volume vol --temp 298.15 > "$OUT"/water/compress.json
"$PY" "$WA" expansion "$W"/water/eos.csv --volume vol --temp T > "$OUT"/water/expansion.json
"$PY" "$WA" diffusion "$W"/water/npt/msd.csv --time t_ps --msd msd_A2 --box "$BOX" --fit 10 60 > "$OUT"/water/diffusion.json
cp "$W"/water/eos.csv "$W"/water/npt/npt.csv "$W"/water/npt/msd.csv "$W"/water/npt/run.txt "$OUT"/water/
"$PY" - "$OUT"/water <<'P'
import json, sys
d = sys.argv[1]
r = {"density_g_cm3": json.load(open(d + "/density.json"))["density_g_cm3"], "compressibility_per_bar": json.load(open(d + "/compress.json"))["compressibility_per_bar"],
     "expansion_per_K": json.load(open(d + "/expansion.json"))["expansion_per_K"]}
json.dump(r, open(d + "/spce_results.json", "w"))
P
"$PY" "$WA" compare "$OUT"/water/spce_results.json > "$OUT"/water/compare.json
cat "$OUT"/water/*.json
