#!/usr/bin/env bash
# Matbench expt_gap and steels: audit with materials-data, then baselines with crystal-property-ml under random and chemical-system splits.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
D="$K"/materials-data/scripts/matdata.py; ML="$K"/crystal-property-ml/scripts/matml.py; EV="$K"/materials-eval/scripts/mateval.py
"$PY" "$D" fetch matbench_expt_gap --out "$W"/gap.csv > /dev/null; "$PY" "$D" fetch matbench_steels --out "$W"/steels.csv > /dev/null
"$PY" "$D" summary "$W"/gap.csv --target gap_expt > "$OUT"/data_expt_gap_summary.json
"$PY" "$D" summary "$W"/steels.csv --target yield_strength > "$OUT"/data_steels_summary.json
"$PY" "$D" audit "$W"/gap.csv --target gap_expt --tol 0.1 > "$OUT"/data_expt_gap_audit.json
for ds in "gap gap_expt" "steels yield_strength"; do set -- "$ds"
  for model in mean knn ridge rf; do
    "$PY" "$ML" cv "$W/$1.csv" --col composition --target "$2" --model "$model" --folds 5 --group none > "$OUT/ml_${1}_random_${model}.json"
    "$PY" "$ML" cv "$W/$1.csv" --col composition --target "$2" --model "$model" --folds 5 --group chemsys > "$OUT/ml_${1}_chemsys_${model}.json"
  done
done
# paired comparison on one held-out fold: rf vs knn, predictions written by evaluate
"$PY" "$ML" split "$W"/gap.csv --col composition --group chemsys --out "$W"/split > "$OUT"/ml_gap_split_report.json
"$PY" "$ML" evaluate "$W"/split/train.csv "$W"/split/test.csv --col composition --target gap_expt --model rf --out "$W"/pred_rf.csv > "$OUT"/ml_gap_chemsys_test_rf.json
"$PY" "$ML" evaluate "$W"/split/train.csv "$W"/split/test.csv --col composition --target gap_expt --model knn --out "$W"/pred_knn.csv > "$OUT"/ml_gap_chemsys_test_knn.json
# same test rows in the same order: put both predictions side by side, then metrics and a paired bootstrap
paste -d, <(cut -d, -f1,2,3 "$W"/pred_rf.csv) <(cut -d, -f3 "$W"/pred_knn.csv) | sed '1s/.*/composition,y_true,rf,knn/' > "$W"/both.csv
MEAN=$(sed -n '2,$p' "$W"/split/train.csv | cut -d, -f2 | awk '{s+=$1} END {printf "%.6f", s/NR}')
"$PY" "$EV" metrics "$W"/both.csv --true y_true --pred rf --train-mean "$MEAN" > "$OUT"/eval_gap_chemsys_rf.json
"$PY" "$EV" compare "$W"/both.csv --true y_true --a rf --b knn > "$OUT"/eval_gap_chemsys_rf_vs_knn.json
echo "outputs in $OUT"
