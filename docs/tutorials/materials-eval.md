---
title: "materials-eval"
parent: "Discover: run the project and the data"
grand_parent: Tutorials
nav_order: 4
---

# Tutorial: Materials evaluation (compare models and generators without fooling yourself)

**Skill:** [`materials-eval`](https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-eval) · **Paper:** none. This is a workflow skill: the scoring step for the lab's property predictors and generators ([MatInformer](https://arxiv.org/abs/2308.16259), [Crystal Twins](https://arxiv.org/abs/2205.01893), [Text to Band Gap](https://arxiv.org/abs/2501.03456), and the crystal generators in the [Materials Knowledge Navigation Agent](https://arxiv.org/abs/2602.11123) work). It makes the honest comparison cheap.

Materials papers are full of comparisons that do not survive a second look: a baseline computed on the test set, an improvement inside the noise, a "novel" generator that returns its training set. This tutorial scores a random forest and a k-nearest-neighbour model on a held-out chemical family, then scores a composition generator and a folder of generated structures.

The data are **real**. Models are trained on Matbench `expt_gap` (4,604 experimental band gaps) with a split that keeps every chemical system on one side; the compositions come from the `materials-data` tutorial's fetch. The generator is the alloy enumeration of `alloy-design`, scored against Matbench `steels`. The structures in step 6 are built here from prototypes, one of them deliberately squashed, and are not database entries. None of the inputs is synthetic, but the squashed structure in step 6 is a deliberate, made-up failure.

## Use cases
- **Regression metrics:** MAE, RMSE, R2 and Spearman against the mean baseline, and per group
- **Two models:** a paired bootstrap that says "better" only when the interval excludes zero
- **Generators:** parseable, valid, unique, novel, diverse
- **Generated structures:** readable, structurally valid, unique, novel, with the failure reasons

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill materials-eval --skill materials-data --skill crystal-property-ml --skill crystal-structure-tools
pip install numpy scikit-learn matminer
cd skills/materials-eval
python ../materials-data/scripts/matdata.py fetch matbench_expt_gap --out gap.csv
python ../materials-data/scripts/matdata.py fetch matbench_steels --out steels.csv
```
`materials-eval` needs numpy; formula and CIF checks call `crystal-structure-tools`. The model training in step 1 is `crystal-property-ml` (scikit-learn).

## 1. Get two sets of predictions on the same held-out rows
Split by chemical system, so no test compound shares its elements with a training compound, then train a forest and a nearest-neighbour model on the training side. (The [`crystal-property-ml` tutorial](crystal-property-ml.md) explains these commands.)

```bash
python ../crystal-property-ml/scripts/matml.py split gap.csv --col composition --group chemsys --out split
```
```
{"group": "chemsys", "seed": 0, "sizes": [3683, 461, 460], "train_vs_test": {"shared_formulas": 0, "shared_chemical_systems": 0, "test_formulas": 460, "test_chemical_systems": 460, "test_fraction_in_shared_chemsys": 0.0}}
```

```bash
python ../crystal-property-ml/scripts/matml.py evaluate split/train.csv split/test.csv --col composition --target gap_expt --model rf  --out pred_rf.csv
python ../crystal-property-ml/scripts/matml.py evaluate split/train.csv split/test.csv --col composition --target gap_expt --model knn --out pred_knn.csv
```

Both runs predict the same 460 test rows in the same order, so the two prediction columns can sit side by side:

```bash
cut -d, -f1,2,3 pred_rf.csv > a.csv; cut -d, -f3 pred_knn.csv > b.csv; paste -d, a.csv b.csv | sed '1s/.*/composition,y_true,rf,knn/' > both.csv; head -3 both.csv
```
```
composition,y_true,rf,knn
AgBi(PS3)2,1.7,1.92397,2.03259
AgBiPbSe3,0.13,0.4868,0.67934
```

## 2. Metrics against the right baseline
The mean baseline is the error of predicting one number everywhere. Without `--train-mean` the skill has to use the mean of the *test* targets, which already knows something about the test set, and it says so:

```bash
python scripts/mateval.py metrics both.csv --true y_true --pred rf
```
```
{
 "model": {
  "n": 460,
  "mae": 0.528,
  "rmse": 0.9577,
  "r2": 0.6453,
  "spearman": 0.7811
 },
 "mean_baseline": {
  "n": 460,
  "mae": 1.2787,
  "rmse": 1.6081,
  "r2": 0.0,
  "spearman": null
 },
 "baseline_source": "mean of the test targets (optimistic: use --train-mean)",
 "skill_vs_baseline": 0.5871
}
```

Pass the mean of the **training** targets instead:

```bash
TM=$(awk -F, 'NR>1{s+=$2;n++} END{printf "%.6f", s/n}' split/train.csv)      # mean of the training targets
python scripts/mateval.py metrics both.csv --true y_true --pred rf --train-mean $TM
```
```
{
 "model": {
  "n": 460,
  "mae": 0.528,
  "rmse": 0.9577,
  "r2": 0.6453,
  "spearman": 0.7811
 },
 "mean_baseline": {
  "n": 460,
  "mae": 1.2577,
  "rmse": 1.6101,
  "r2": -0.0025,
  "spearman": null
 },
 "baseline_source": "training mean supplied",
 "skill_vs_baseline": 0.5802
}
```

Read `skill_vs_baseline`: 1 minus MAE over the baseline MAE, here **0.58**: the forest's error is 0.528 eV against 1.258 eV for the mean. The test-mean version gave a baseline of 1.279 eV and a skill of 0.587. The difference is small here because the two means are close; on a split where a family with unusual values lands in the test set it can be large, so always pass `--train-mean`.

## 3. Averages hide groups
Split the same predictions by whether the compound is a metal (experimental gap exactly 0) or has a gap:

```bash
python scripts/mateval.py metrics grouped.csv --true y_true --pred rf --group kind --train-mean $TM
```
```
{
 "model": {
  "n": 460,
  "mae": 0.528,
  "rmse": 0.9577,
  "r2": 0.6453,
  "spearman": 0.7811
 },
 "mean_baseline": {
  "n": 460,
  "mae": 1.2577,
  "rmse": 1.6101,
  "r2": -0.0025,
  "spearman": null
 },
 "baseline_source": "training mean supplied",
 "skill_vs_baseline": 0.5802,
 "by_group": {
  "gapped": {
   "n": 192,
   "mae": 0.7671,
   "rmse": 1.2432,
   "r2": 0.3824,
   "spearman": 0.7312
  },
  "metal": {
   "n": 268,
   "mae": 0.3567,
   "rmse": 0.6835,
   "r2": null,
   "spearman": null
  }
 }
}
```

The forest's error is 0.36 eV on the 268 metals and **0.77 eV on the 192 compounds with a gap**, and R2 on the gapped compounds is only 0.38. The overall 0.528 eV is mostly the easy metals. (R2 and Spearman are `null` for the metals because their target has no variance.)

## 4. Is one model really better?

```bash
python scripts/mateval.py compare both.csv --true y_true --a rf --b knn
```
```
{
 "n": 460,
 "mae_a": 0.528,
 "mae_b": 0.6302,
 "mae_a_minus_b": -0.1023,
 "ci95": [
  -0.1574,
  -0.0486
 ],
 "bootstraps": 4000,
 "verdict": "rf is better (lower MAE)",
 "caveat": "rows are treated as independent; with grouped data (same chemical system) the interval is too narrow"
}
```

The paired MAE difference is -0.102 eV (forest minus nearest neighbour) and its 95% bootstrap interval, [-0.157, -0.049], excludes zero, so the verdict is "better". The interval is a lower bound on the real uncertainty: rows from the same chemical system are not independent, which the `caveat` says. If the interval had straddled zero the verdict would be "no clear difference", whatever the two MAEs looked like.

## 5. Score a generator
`alloy-design` can enumerate compositions on a grid. Treated as a generator and scored against the Matbench steels table:

```bash
python scripts/mateval.py generator ../../docs/results/alloy/enum_all.csv --col composition --train steels.csv
```
```
{
 "n_generated": 792,
 "parseable": 1.0,
 "charge_plausible_or_not_applicable": 1.0,
 "valid": 1.0,
 "unique": 1.0,
 "novel_of_unique": 1.0,
 "n_unique_novel": 792,
 "n_elements_used": 11,
 "chemical_systems": 792,
 "unparseable_examples": [],
 "mean_pairwise_distance": 0.5038,
 "element_entropy_bits": 3.459,
 "note": "validity here is a composition check; structure validity needs `cifs`. Novelty is exact reduced-formula match, so a polymorph of a known compound counts as known."
}
```

All 792 compositions parse, are unique and are novel, with 11 elements used and a mean pairwise distance of 0.50. Treat the 100% novelty with suspicion: the enumeration is a regular grid of equimolar-style alloys, and the steels in the training table are industrial compositions with trace elements, so exact-formula matches are impossible. Novelty here means only "not literally in the table". Validity is a composition check, and `novel_of_unique` counts a polymorph of a known compound as known.

## 6. Score generated structures
Four structures, built from prototypes: rock-salt NaCl, zincblende GaAs, rock-salt MgO, and a NaCl with a lattice constant of 1.5 A instead of 5.64 A (the kind of collapsed cell a bad generator produces). `formulas.txt` holds one "training" formula, `NaCl`.

```bash
# build gen/NaCl.cif, gen/GaAs.cif, gen/MgO.cif and a squashed gen/squashed_NaCl.cif (a = 1.5 A) with crystal-structure-tools, then:
echo NaCl > formulas.txt
python scripts/mateval.py cifs gen --train-formulas formulas.txt
```
```
{
 "n_files": 4,
 "readable": 4,
 "valid": 0.75,
 "unique_formula_volume": 1.0,
 "novel_formula": 0.5,
 "failure_reasons": {
  "8 site(s) closer than 0.6 x the sum of covalent radii, e.g. ": 1,
  "density 115.02 g/cm3 is outside 0.3-25": 1
 },
 "density_range_g_cm3": [
  2.164,
  115.018
 ]
}
```

Four files are readable and three are valid (0.75). The squashed cell is caught twice: atoms closer than 0.6 times the sum of covalent radii, and a density of 115 g/cm3. Half the formulas are novel against `formulas.txt`: NaCl appears twice (the real cell and the squashed one), GaAs and MgO are not in the "training" list. Structural validity is not stability: a valid structure still needs an energy and a convex hull ([`phase-stability`](phase-stability.md)).

## 7. Report it properly
Give the numbers with the split used (random, chemical-system or time), the baseline and its source, and say what the split measures: a random split of data with near-duplicates measures interpolation. Record the files in the pipeline ledger ([`materials-pipeline`](materials-pipeline.md)). The recorded outputs of this experiment are in [`docs/results/`](../results/) (`eval_gap_chemsys_rf.json`, `eval_gap_chemsys_rf_vs_knn.json`).

## What this does not tell you
A good composition check does not make a stable material. Diversity is a composition-space distance, not a structural one. The bootstrap assumes exchangeable rows, so for grouped or temporal data resample groups yourself. Errors are explicit: a missing column, fewer than three rows or an empty generator list raises instead of returning a number.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a predictions CSV with any column names (`--true <column> --pred <column>`, a second model with `--b`), a generated-composition CSV (`generator --col <column> --train <file> --train-col <column>`) or a folder of CIFs.
- **Names that are fixed:** none: every column is named on the command line.
- **In the pipeline:** In a project, this skill fills the **triage** stage of the `crystal` flow (columns `density_g_cm3`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
