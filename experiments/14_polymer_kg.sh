#!/usr/bin/env bash
# Glass transition of a Kremer-Grest bead-spring polymer melt (30 chains of 50 beads, LJ units) from a real LAMMPS cooling scan,
# with the equilibration gate and the hinge fit of polymer-md. Needs: pip install lammps mpich numpy.  About 10 minutes.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
PM="$K"/polymer-md/scripts/polymd.py
mkdir -p "$OUT"/polymer "$W"/polymer
for sd in 1 2 3; do "$PY" "$R"/experiments/lammps_runs.py polymer "$W"/polymer/s$sd $sd & done; wait      # three independent melts
for sd in 1 2 3; do
  "$PY" "$PM" converge "$W"/polymer/s$sd/thermo.csv --col density > "$OUT"/polymer/converge_seed$sd.json
  "$PY" "$PM" tg "$W"/polymer/s$sd/cooling.csv --t T --y density > "$OUT"/polymer/tg_seed$sd.json
  cp "$W"/polymer/s$sd/cooling.csv "$OUT"/polymer/cooling_seed$sd.csv; cp "$W"/polymer/s$sd/thermo.csv "$OUT"/polymer/thermo_seed$sd.csv
done
"$PY" - "$OUT"/polymer <<'P'
import json, sys, numpy as np
t = [json.load(open(f"{sys.argv[1]}/tg_seed{i}.json"))["tg_K"] for i in (1, 2, 3)]
json.dump({"tg_reduced_per_seed": t, "mean": round(float(np.mean(t)), 4), "std": round(float(np.std(t, ddof=1)), 4)}, open(f"{sys.argv[1]}/tg_summary.json", "w"), indent=1)
P
cat "$OUT"/polymer/tg_summary.json
