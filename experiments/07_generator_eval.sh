#!/usr/bin/env bash
# Score the alloy-design enumeration as if it were a generator: how many candidates parse, are unique, and are not already in the Matbench steels table.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
EV="$K"/materials-eval/scripts/mateval.py; DA="$K"/materials-data/scripts/matdata.py
head -1 "$OUT"/alloy/enum_all.csv
"$PY" "$DA" fetch matbench_steels --out "$W"/steels.csv > /dev/null
"$PY" "$EV" generator "$OUT"/alloy/enum_all.csv --col composition --train "$W"/steels.csv > "$OUT"/alloy/enum_generator_eval.json
cat "$OUT"/alloy/enum_generator_eval.json
