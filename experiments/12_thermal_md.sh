#!/usr/bin/env bash
# Thermal conductivity of solid argon (Lennard-Jones, 60 K) from real LAMMPS runs, analysed with thermal-transport-md:
# Green-Kubo from four independent 1.6 ns NVE heat-flux series, and Mueller-Plathe NEMD at four box lengths with a 1/L extrapolation.
# Needs: pip install lammps mpich numpy.  Takes about three minutes. The NEMD profiles and run summaries are recorded with the analysis; the 3 MB heat-flux series stay in $W.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
TH="$K"/thermal-transport-md/scripts/thermal.py; LR="$R"/experiments/lammps_runs.py
mkdir -p "$OUT"/thermal "$W"/thermal
for sd in 1 2 3 4; do "$PY" "$LR" gk "$W"/thermal/gk$sd $sd & done; wait      # four independent runs (different velocity seeds)
for sd in 1 2 3 4; do
  V=$(awk '/volume_A3/{print $2}' "$W"/thermal/gk$sd/run.txt)
  "$PY" "$TH" green-kubo "$W"/thermal/gk$sd/flux.csv --dt-ps 0.02 --volume "$V" --temp 60 --dir avg --corr-ps 20 --plateau 8 18 > "$OUT"/thermal/green_kubo_seed$sd.json
done
"$PY" - "$OUT"/thermal <<'P'
import json, sys, numpy as np
k = [json.load(open(f"{sys.argv[1]}/green_kubo_seed{i}.json"))["kappa_W_mK"] for i in range(1, 5)]
json.dump({"kappa_W_mK_per_run": k, "mean": round(float(np.mean(k)), 4), "std": round(float(np.std(k, ddof=1)), 4), "sem": round(float(np.std(k, ddof=1) / 2), 4), "runs": 4}, open(f"{sys.argv[1]}/green_kubo.json", "w"), indent=1)
P
echo "L_nm,kappa" > "$W"/thermal/sizes.csv
for lx in 12 18 24 36; do
  "$PY" "$LR" nemd "$W"/thermal/nemd_$lx $lx
  P=$(awk '/power_eV_ps/{print $2}' "$W"/thermal/nemd_$lx/run.txt); A=$(awk '/area_A2/{print $2}' "$W"/thermal/nemd_$lx/run.txt); LA=$(awk '/length_A/{print $2}' "$W"/thermal/nemd_$lx/run.txt)
  mkdir -p "$OUT"/thermal/nemd_$lx; cp "$W"/thermal/nemd_$lx/profile.csv "$W"/thermal/nemd_$lx/run.txt "$OUT"/thermal/nemd_$lx/
  "$PY" "$TH" nemd "$W"/thermal/nemd_$lx/profile.csv --power-eV-ps "$P" --area "$A" --two-sided --fit 0.1 0.4 > "$OUT"/thermal/nemd_$lx.json
  k=$("$PY" -c "import json; print(json.load(open('$OUT/thermal/nemd_$lx.json'))['kappa_W_mK'])")
  echo "$(awk -v l="$LA" 'BEGIN{printf "%.3f", l/10}'),$k" >> "$W"/thermal/sizes.csv
done
cp "$W"/thermal/sizes.csv "$OUT"/thermal/sizes.csv
"$PY" "$TH" size "$W"/thermal/sizes.csv --length L_nm --kappa kappa > "$OUT"/thermal/size_extrapolation.json
cat "$OUT"/thermal/green_kubo.json | head -12; cat "$OUT"/thermal/sizes.csv "$OUT"/thermal/size_extrapolation.json
