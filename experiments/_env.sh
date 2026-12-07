# shared by all experiments: PY = python with numpy, scikit-learn, ase, matminer (and mace-torch for the mace-mp rows)
: "${PY:=python3}"
R="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
K="$R/skills"; OUT="$R/docs/results"; W="${W:-$(mktemp -d)}"; mkdir -p "$OUT" "$W"
