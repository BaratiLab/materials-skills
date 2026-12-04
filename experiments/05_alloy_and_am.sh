#!/usr/bin/env bash
# High-entropy-alloy candidate screen with alloy-design, and laser powder-bed process maps for five alloys with additive-manufacturing.
set -euo pipefail; source "$(dirname "$0")/_env.sh"
AL="$K"/alloy-design/scripts/alloy.py; AM="$K"/additive-manufacturing/scripts/am.py; mkdir -p "$OUT"/alloy "$OUT"/am
"$PY" "$AL" rules > "$OUT"/alloy/rules.txt
"$PY" "$AL" descriptors CoCrFeMnNi > "$OUT"/alloy/cantor.json; "$PY" "$AL" descriptors Al0.5CoCrFeNi > "$OUT"/alloy/al05cocrfeni.json; "$PY" "$AL" descriptors NbMoTaW > "$OUT"/alloy/nbmotaw.json
for rule in fcc bcc ss; do
  "$PY" "$AL" enumerate Co Cr Fe Mn Ni Al Cu V Ti Nb Mo --size 4 5 --rule "$rule" --top 10000 --csv-out "$OUT"/alloy/enum_"$rule".csv > /dev/null
done
"$PY" "$AL" enumerate Co Cr Fe Mn Ni Al Cu V Ti Nb Mo --size 4 5 --top 10000 --csv-out "$OUT"/alloy/enum_all.csv > /dev/null
wc -l "$OUT"/alloy/enum_*.csv
"$PY" "$AM" meltpool 316L --power 200 --speed 800 > "$OUT"/am/316L_200W_800mms.json
for m in 316L 17-4PH Ti-6Al-4V IN718 AlSi10Mg; do
  "$PY" "$AM" window "$m" --power 100 400 --speed 400 1600 --n 7 --csv-out "$OUT"/am/window_"$m".csv > "$OUT"/am/window_"$m".txt
  tail -1 "$OUT"/am/window_"$m".txt; done
