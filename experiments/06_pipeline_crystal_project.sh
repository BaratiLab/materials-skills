#!/usr/bin/env bash
# One project through the whole `crystal` flow of materials-pipeline, calling the other skills for every stage:
#   "which cubic binaries are wide-gap (>= 3 eV)?"  23 rocksalt and zincblende binaries, built, validated, relaxed with MACE-MP-0, and their experimental gaps
#   predicted by a random forest trained on Matbench expt_gap with the candidates removed from the training table.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
P="$K"/materials-pipeline/scripts/pipeline.py; CR="$K"/crystal-structure-tools/scripts/crystal.py; RX="$K"/mlip-relaxation/scripts/relax.py
DA="$K"/materials-data/scripts/matdata.py; ML="$K"/crystal-property-ml/scripts/matml.py; EV="$K"/materials-eval/scripts/mateval.py
PROJ="$OUT"/project_cubic_binaries; rm -rf "$PROJ"; mkdir -p "$W"/cif "$W"/validate "$W"/relax
TR="$W"/transcript.txt; : > "$TR"
show() { local shown="$*"; shown=${shown//$K\//}; shown=${shown//$W\//}; shown=${shown//$PROJ/proj}; shown=${shown//$PY/python}; printf '$ %s\n' "$shown" >> "$TR"; "$@" | tee -a "$TR"; }   # run and record, like a terminal
cat > "$W"/candidates.csv <<'EOT'
composition,proto,a_seed
LiF,rocksalt,4.026
NaF,rocksalt,4.634
KF,rocksalt,5.347
LiCl,rocksalt,5.130
NaCl,rocksalt,5.640
KCl,rocksalt,6.293
NaBr,rocksalt,5.970
KBr,rocksalt,6.600
NaI,rocksalt,6.470
KI,rocksalt,7.070
MgO,rocksalt,4.212
CaO,rocksalt,4.810
SrO,rocksalt,5.160
MgS,rocksalt,5.200
CaS,rocksalt,5.690
GaP,zincblende,5.451
GaAs,zincblende,5.653
InP,zincblende,5.869
InAs,zincblende,6.058
ZnS,zincblende,5.409
ZnSe,zincblende,5.668
ZnTe,zincblende,6.100
CdTe,zincblende,6.480
EOT
show "$PY" "$P" init "$PROJ" --name "Wide-gap cubic binaries" --target "experimental band gap >= 3 eV" --modality crystal
show "$PY" "$P" add "$PROJ" --file "$W"/candidates.csv --col composition --source "hand-written list of cubic binaries"
"$PY" "$P" advance "$PROJ"; "$PY" "$P" advance "$PROJ"                      # scope -> generate -> triage
while IFS=, read -r f proto a; do [ "$f" = composition ] && continue
  sp=$("$PY" -c "import sys; sys.path.insert(0,'$K/crystal-structure-tools/scripts'); import crystal as C; print(' '.join(C.parse_formula('$f')))")
  "$PY" "$CR" proto "$proto" $sp --a $(awk -v a="$a" 'BEGIN{printf "%.4f", a*1.05}') --out "$W"/cif/"$f".cif > /dev/null
  "$PY" "$CR" validate "$W"/cif/"$f".cif > "$W"/validate/"$f".json || true
done < "$W"/candidates.csv
show "$PY" "$P" collect "$PROJ" --stage triage --files "$W"/validate/*.json --fields density_g_cm3=density_g_cm3,valid_structure=valid
show "$PY" "$P" gate "$PROJ" --stage triage --rule "density_g_cm3>=1.5" --rule "valid_structure==True"
"$PY" "$P" advance "$PROJ"                                              # -> relax
for f in $(ls "$W"/cif | sed 's/.cif//'); do "$PY" "$RX" relax "$W"/cif/"$f".cif --calc mace-mp --fmax 0.02 --out "$W"/relax/"$f".cif > "$W"/relax/"$f".json 2> /dev/null; done
show "$PY" "$P" collect "$PROJ" --stage relax --files "$W"/relax/*.json --fields energy_per_atom_eV=after.energy_per_atom_eV,a_relaxed_A=lattice_A.0
"$PY" "$P" advance "$PROJ"                                              # -> predict
# predict: remove the candidates from the training table, then train and predict; also score the labelled ones
"$PY" "$DA" fetch matbench_expt_gap --out "$W"/gap.csv > /dev/null
"$PY" "$DA" filter "$W"/gap.csv --not-in "$W"/candidates.csv --not-in-col composition --out "$W"/train.csv > "$OUT"/pipeline_train_filter.json
"$PY" "$DA" filter "$W"/gap.csv --keep-in "$W"/candidates.csv --keep-in-col composition --out "$W"/labelled.csv > "$OUT"/pipeline_labelled_filter.json
"$PY" "$ML" predict "$W"/train.csv "$W"/candidates.csv --col composition --target gap_expt --model rf --out "$W"/pred.csv > "$OUT"/pipeline_predict.json
show "$PY" "$P" record "$PROJ" --stage predict --file "$W"/pred.csv --key composition --cols pred_value,gap_expt_pred_std --rename gap_expt_pred=pred_value
"$PY" "$ML" evaluate "$W"/train.csv "$W"/labelled.csv --col composition --target gap_expt --model rf --out "$W"/labelled_pred.csv > "$OUT"/pipeline_labelled_eval.json
cp "$W"/labelled_pred.csv "$OUT"/pipeline_labelled_pred.csv
"$PY" "$EV" metrics "$W"/labelled_pred.csv --true y_true --pred y_pred --train-mean $(awk -F, 'NR>1{s+=$2;n++} END{printf "%.5f", s/n}' "$W"/train.csv) > "$OUT"/pipeline_labelled_metrics.json
# the relaxed structures, scored as if they were generator output
"$PY" "$EV" cifs "$W"/relax > "$OUT"/pipeline_relaxed_cifs_eval.json
show "$PY" "$P" gate "$PROJ" --stage predict --rule "pred_value>=3.0"
"$PY" "$P" advance "$PROJ"                                              # -> report
"$PY" "$P" report "$PROJ" --top 12 --by pred_value --out "$PROJ"/report.md
cp "$TR" "$PROJ"/transcript.txt
"$PY" "$P" status "$PROJ" > "$PROJ"/status.json; cat "$PROJ"/report.md | head -60

"$PY" "$R"/tools/scrub_paths.py "$OUT" "$W"   # recorded results never name this machine's paths
