# Tutorial: Agent-discovered XC functionals (constraints and benchmark errors)

**Skill:** [`xc-functional-check`](https://github.com/BaratiLab/materials-skills/tree/main/skills/xc-functional-check) · **Source:**
- Achuth Chandrasekhar, Amir Barati Farimani, *Agent-Guided Discovery of Exchange-Correlation Functionals with Physics-based Validation*, arXiv 2026, [arXiv:2611.13329](https://arxiv.org/abs/2611.13329)

A functional proposed by an agent must respect exact constraints and must beat its baseline on held-out data, dataset by dataset. The benchmark table here is **synthetic** (two datasets, kcal/mol).

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill xc-functional-check
cd skills/xc-functional-check
cp -r ../../docs/tutorials/data/xc-functional-check/. .    # the tutorial's input files
```
Inputs used below (`energies.csv`) are in [`docs/tutorials/data/xc-functional-check/`](data/xc-functional-check/).

## 1. Constraints on an exchange form
```bash
python scripts/xc.py constraints --form pbe  # output trimmed to the keys shown
```
```
{
 "uniform_gas_limit": true,
 "mu_small_s": 0.21951,
 "max_Fx_on_grid": 1.77559,
 "lieb_oxford_local_bound_1.804": true,
 "monotone_nondecreasing": true
}
```
```bash
python scripts/xc.py constraints --form revpbe  # output trimmed to the keys shown
```
```
{
 "max_Fx_on_grid": 2.17818,
 "lieb_oxford_local_bound_1.804": false,
 "first_violation_s": 3.22
}
```

## 2. Splits
```bash
python scripts/xc.py splits energies.csv --split split
```
```
{
 "counts": {
  "test": 8,
  "train": 16
 },
 "reactions_in_several_splits": 0,
 "examples": [],
 "clean": true,
 "rule": "fit parameters on train only; choose among candidates on validation; touch test once"
}
```

## 3. Held-out errors against the baseline
```bash
python scripts/xc.py errors energies.csv --baseline wB97M-V --split split --only test  # output trimmed to the keys shown
```
```
{
 "n_reactions": 8,
 "wtmad2_style": {
  "wB97M-V": 2.8178,
  "candidate": 2.0626
 },
 "mean_normalized_error_ratio": {
  "candidate": 0.715
 },
 "datasets_better_than_baseline": {
  "candidate": 2
 }
}
```
