#!/usr/bin/env bash
# Relax cubic prototypes with EMT (where it covers the elements) and MACE-MP-0, from a start 5% too large, and compare the lattice constant with experiment.
# Experimental room-temperature lattice constants (angstrom) are the standard tabulated values; they are listed in tools/summarize_relax.py.
set -uo pipefail; source "$(dirname "$0")/_env.sh"
CR="$K"/crystal-structure-tools/scripts/crystal.py; RX="$K"/mlip-relaxation/scripts/relax.py; mkdir -p "$OUT"/relax
# name proto species a_expt
while read -r name proto sp a; do
  [ -z "$name" ] && continue
  start=$(awk -v a="$a" 'BEGIN{printf "%.4f", a*1.05}')
  "$PY" "$CR" proto "$proto" ${sp//_/ } --a "$start" --out "$W/$name.cif" > /dev/null
  for calc in emt mace-mp; do
    [ "$calc" = emt ] && case "$name" in Cu|Ag|Au|Ni|Pd|Pt|Al) ;; *) continue;; esac   # EMT covers only these
    "$PY" "$RX" relax "$W/$name.cif" --calc "$calc" --out "$W/${name}_$calc.cif" --fmax 0.02 --steps 300 > "$OUT/relax/${name}_$calc.json" 2> "$W/err.txt" || echo "failed: $name $calc" >&2
  done
done <<'EOT'
Cu fcc Cu 3.615
Ag fcc Ag 4.086
Au fcc Au 4.078
Ni fcc Ni 3.524
Pd fcc Pd 3.891
Pt fcc Pt 3.924
Al fcc Al 4.050
Fe bcc Fe 2.866
W bcc W 3.165
Mo bcc Mo 3.147
Si diamond Si 5.431
Ge diamond Ge 5.658
GaAs zincblende Ga_As 5.653
ZnS zincblende Zn_S 5.409
NaCl rocksalt Na_Cl 5.640
KCl rocksalt K_Cl 6.293
LiF rocksalt Li_F 4.026
MgO rocksalt Mg_O 4.212
CaF2 fluorite Ca_F 5.463
CsCl cscl Cs_Cl 4.123
SrTiO3 perovskite Sr_Ti_O 3.905
EOT
"$PY" "$R"/tools/summarize_relax.py "$OUT"/relax > "$OUT"/relax_summary.csv && cat "$OUT"/relax_summary.csv

"$PY" "$R"/tools/scrub_paths.py "$OUT" "$W"   # recorded results never name this machine's paths
