---
title: "materials-data"
parent: "Discover: run the project and the data"
grand_parent: Tutorials
nav_order: 3
---

# Tutorial: Materials data (audit the table before you train on it)

**Skill:** [`materials-data`](https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-data) · **Source of the data:** the Matbench benchmark, Dunn et al., *Benchmarking materials property prediction methods: the Matbench test set and Automatminer reference algorithm*, npj Computational Materials 6, 138 (2020), [doi:10.1038/s41524-020-00406-3](https://doi.org/10.1038/s41524-020-00406-3). No lab paper: this is a workflow skill. It is the first step of the lab's data-driven studies, such as [MatInformer](https://arxiv.org/abs/2308.16259) and [Crystal Twins](https://arxiv.org/abs/2205.01893), where results depend on the table.

Most materials-ML disappointments start in the table: the same compound listed twice with different labels, one chemical family making up half the rows, a target that is zero for half of them. This skill shows those problems before a model is trained, and fetches the standard Matbench tasks so results can be compared with published ones.

Everything below runs on **real data**: Matbench `expt_gap` (4,604 experimental band gaps) and `steels` (312 yield strengths), downloaded through matminer when you run the commands. Nothing here is synthetic, and the tutorial ships no data files of its own.

## Use cases
- **Pick a benchmark:** size, target, unit and input kind of the 13 Matbench tasks
- **Summarise a table:** usable rows, duplicates, element and chemical-system coverage, the mean-baseline error any model must beat
- **Audit labels:** formulas that appear more than once with labels that disagree
- **Subset:** by element, by target value, or by removing the candidates from the training table

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill materials-data --skill crystal-structure-tools
pip install matminer      # only for `fetch`; everything else is standard library
cd skills/materials-data
```
`materials-data` calls `crystal-structure-tools` to parse formulas, so install both.

## 1. Pick a dataset

```bash
python scripts/matdata.py datasets      # JSON; shown here as a table
```
```
matbench_dielectric         4764  refractive index n (-), structure, regression
matbench_expt_gap           4604  experimental band gap (eV), composition, regression
matbench_expt_is_metal      4921  experimental metallicity (-), composition, classification
matbench_glass              5680  metallic glass formability (-), composition, classification
matbench_jdft2d              636  exfoliation energy (DFT) (meV/atom), structure, regression
matbench_log_gvrh          10987  log10 shear modulus (DFT) (log10 GPa), structure, regression
matbench_log_kvrh          10987  log10 bulk modulus (DFT) (log10 GPa), structure, regression
matbench_mp_e_form        132752  formation energy (DFT) (eV/atom), structure, regression
matbench_mp_gap           106113  PBE band gap (DFT) (eV), structure, regression
matbench_mp_is_metal      106113  metallicity (DFT) (-), structure, classification
matbench_perovskites       18928  formation energy of perovskites (DFT) (eV/unit cell), structure, regression
matbench_phonons            1265  last phonon DOS peak (1/cm), structure, regression
matbench_steels              312  yield strength (MPa), composition, regression
```

## 2. Fetch two tasks
`fetch` downloads a task through matminer and flattens it to `composition,target`. Structure tasks keep only the reduced formula; fetch structures with matminer if you need coordinates. (matminer also prints a download line and a progress bar, omitted below.)

```bash
python scripts/matdata.py fetch matbench_expt_gap --out gap.csv
```
```
{
 "dataset": "matbench_expt_gap",
 "rows": 4604,
 "target_column": "gap_expt",
 "unit": "eV",
 "file": "gap.csv",
 "note": "structure datasets are flattened to reduced formula and target; fetch structures with matminer directly if you need coordinates"
}
```

```bash
python scripts/matdata.py fetch matbench_steels --out steels.csv
```
```
{
 "dataset": "matbench_steels",
 "rows": 312,
 "target_column": "yield_strength",
 "unit": "MPa",
 "file": "steels.csv",
 "note": "structure datasets are flattened to reduced formula and target; fetch structures with matminer directly if you need coordinates"
}
```

## 3. Summarise, and read the flags

```bash
python scripts/matdata.py summary gap.csv --target gap_expt
```
```
{
 "rows": 4604,
 "usable": 4604,
 "unusable": 0,
 "unusable_examples": [],
 "unique_formulas": 4601,
 "duplicate_rows": 3,
 "n_elements": 81,
 "most_common_elements": [
  [
   "O",
   1090
  ],
  [
   "Se",
   674
  ],
  [
   "S",
   651
  ],
  [
   "Te",
   417
  ],
  [
   "Cu",
   388
  ],
  [
   "Ga",
   371
  ],
  [
   "In",
   365
  ],
  [
   "Ge",
   354
  ]
 ],
 "chemical_systems": 3705,
 "largest_systems": [
  {
   "elements": "Ge-Si",
   "formulas": 23
  },
  {
   "elements": "As-Ga-In-P",
   "formulas": 17
  },
  {
   "elements": "Bi-Se-Te",
   "formulas": 14
  }
 ],
 "largest_system_share": 0.005,
 "target": {
  "min": 0.0,
  "q25": 0.0,
  "median": 0.0,
  "q75": 1.8125,
  "max": 11.7,
  "mean": 0.976,
  "sd": 1.4449,
  "zeros": 2450
 },
 "mean_baseline_mae": 1.1432,
 "flags": [
  "3 rows repeat a formula: audit them before splitting"
 ]
}
```

What to read:
- **`target`:** 2,450 of the 4,604 gaps are exactly 0 (the metals), more than half. A model that predicts a small number for everything already does reasonably.
- **`mean_baseline_mae`:** predicting the mean (0.976 eV) everywhere gives an error of **1.143 eV**. That is the number any model must beat, and it is the reason `materials-eval` always asks for a baseline.
- **`flags`:** three formulas repeat. The next step looks at them.
- **`largest_system_share`:** 0.5%. No chemical system dominates, so a random split leaks little through shared chemistry. Compare with the steels below.

## 4. Audit conflicting labels

```bash
python scripts/matdata.py audit gap.csv --target gap_expt --tol 0.1
```
```
{
 "duplicated_formulas": 3,
 "rows_in_duplicates": 6,
 "conflicting_formulas": 3,
 "tolerance": "10% of the mean",
 "worst": [
  {
   "formula": "Cu0.6429S0.3571",
   "n": 2,
   "values": [
    2.3,
    0.0
   ],
   "spread": 2.3
  },
  {
   "formula": "Cu0.1111In0.3333Se0.5556",
   "n": 2,
   "values": [
    1.24,
    0.6
   ],
   "spread": 0.64
  },
  {
   "formula": "Se0.5Te0.5",
   "n": 2,
   "values": [
    1.0,
    1.58
   ],
   "spread": 0.58
  }
 ],
 "advice": "average or drop conflicting labels, and keep all copies of a formula in the same split"
}
```

Three formulas are listed twice, and every pair disagrees by more than 10% of its mean. The worst is `Cu0.6429S0.3571` (Cu9S5): 2.3 eV in one row and 0.0 in the other. These are probably different polymorphs or different measurements (the skill compares reduced compositions, so polymorphs count as duplicates). It cannot say which is right. Average or drop them, and keep both copies in the same split.

## 5. A table with one dominant family

```bash
python scripts/matdata.py summary steels.csv --target yield_strength      # key lines
```
```
rows: 312
unique_formulas: 312
chemical_systems: 12
largest_systems: [{"elements": "Al-C-Co-Cr-Fe-Mn-Mo-Nb-Ni-Si-Ti-V", "formulas": 158}, {"elements": "Al-C-Co-Cr-Fe-Mn-Mo-Nb-Ni-Si-V", "formulas": 75}, {"elements": "Al-C-Co-Cr-Fe-Mn-Mo-N-Nb-Ni-Si-V", "formulas": 34}]
largest_system_share: 0.5064
target: {"min": 1005.9, "q25": 1219.475, "median": 1344.2, "q75": 1576.075, "max": 2510.3, "mean": 1420.9984, "sd": 301.41, "zeros": 0}
mean_baseline_mae: 229.3743
flags: ["one chemical system holds 51% of formulas: a random split will leak it"]
```

312 steels, 12 chemical systems, and the largest system holds 158 of them, over half. The flag says what that means: a random split will put near-identical steels in both train and test, and the score will describe interpolation inside one family. `crystal-property-ml` splits by chemical system for this reason.

## 6. Subset the table
Keep the copper-containing compounds with a gap of at least 1 eV:

```bash
python scripts/matdata.py filter gap.csv --has Cu --where "gap_expt>=1" --out sub.csv; head -4 sub.csv
```
```
{
 "in": 4604,
 "kept": 160,
 "file": "sub.csv"
}
composition,gap_expt
AlCuS2,3.5
AlCuTe2,2.06
Ba2ThCu2Se5,1.75
```

`--only Cu,S,Se,Te` would further restrict the compounds to those made of those elements. `filter` also removes or keeps rows that appear in another file (`--not-in candidates.csv`, `--keep-in candidates.csv`). The `crystal` flow experiment uses that to take the candidates out of the training table before predicting them ([`experiments/06_pipeline_crystal_project.sh`](../../experiments/06_pipeline_crystal_project.sh)).

## 7. Hand over
The cleaned file goes to [`crystal-property-ml`](crystal-property-ml.md) for leakage-aware splits and baselines, and the file and its summary are recorded in the pipeline ledger ([`materials-pipeline`](materials-pipeline.md)). Recorded outputs of this tutorial's commands are in [`docs/results/`](../results/) (`data_expt_gap_summary.json`, `data_expt_gap_audit.json`, `data_steels_summary.json`).

## What this does not tell you
The audit sees labels in the table, not whether a measurement is right. Formulas are compared as reduced compositions, so polymorphs of one compound count as duplicates. Datasets from different sources need units and conditions reconciled by hand. Matbench sizes and units are those of the published benchmark; `fetch` reports the rows actually downloaded.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** any CSV with a formula column and a target column (`--comp <formula column> --target <target column>`).
- **Names that are fixed:** `--comp` defaults to `composition`; pass the name your file uses.
- **In the pipeline:** This skill is a check on the trust ladder (`pipeline.py checks`) and fills no candidate column; cite its result in the report's caveats.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
