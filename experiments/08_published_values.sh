#!/usr/bin/env bash
# The new skills on published numbers: Catalyst-Agent's ORR and CO2RR logs re-screened, the single-site water model c34 graded, PBE and revPBE checked against exact constraints.
set -euo pipefail; source "$(dirname "$0")/_env.sh"; cd "$W"   # outputs name files relative to the work folder
D="$R/experiments/data"; CS="$K/catalyst-screening/scripts/screen.py"; P="$OUT/published"; mkdir -p "$P"
"$PY" "$CS" screen "$D/catalyst_agent_orr.csv" --reaction ORR --out orr.csv > "$P/orr_screen.json"
"$PY" "$R/tools/summarize_catalyst_agent.py" orr "$D/catalyst_agent_orr.csv" orr.csv > "$P/orr_vs_log.json"
"$PY" "$CS" screen "$D/catalyst_agent_co2rr.csv" --reaction CO2RR --out co2rr.csv > "$P/co2rr_screen.json"
"$PY" "$R/tools/summarize_catalyst_agent.py" co2rr "$D/catalyst_agent_co2rr.csv" co2rr.csv > "$P/co2rr_vs_log.json"
"$PY" "$K/water-model-validation/scripts/water.py" compare "$D/water_c34.json" > "$P/water_c34.json"
for f in pbe revpbe; do "$PY" "$K/xc-functional-check/scripts/xc.py" constraints --form $f > "$P/xc_$f.json"; done
cat "$P/orr_vs_log.json" "$P/co2rr_vs_log.json"
