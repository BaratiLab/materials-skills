# Tutorial: AugLiChem (crystal augmentation without leakage)

**Skill:** [`crystal-augmentation`](https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-augmentation) · **Source:**
- Rishikesh Magar, Yuyang Wang, Cooper Lorsung, Chen Liang, Hariharan Ramasubramanian, Peiyuan Li, Amir Barati Farimani, *AugLiChem: Data Augmentation Library of Chemical Structures for Machine Learning*, arXiv 2021, [arXiv:2111.15112](https://arxiv.org/abs/2111.15112)

Three training crystals (NaCl, Si, GaAs built with ase) are augmented, checked and audited.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill crystal-augmentation
pip install numpy ase
cd skills/crystal-augmentation
cp -r ../../docs/tutorials/data/crystal-augmentation/. .    # the tutorial's input files
```
Inputs used below (`train_cifs`, `train_ids.csv`, `test_ids.csv`) are in [`docs/tutorials/data/crystal-augmentation/`](data/crystal-augmentation/). The structures are idealised prototypes built with `ase`, not database entries.

## 1. Augment the training parents
```bash
python scripts/augment.py augment train_cifs/ --out aug/ --ops perturb,rotate,swap,translate,remove --n 2 --sigma 0.03 --frac 0.25
```
```
{
 "parents": 3,
 "children": 30,
 "ops": [
  "perturb",
  "rotate",
  "swap",
  "translate",
  "remove"
 ],
 "out": "aug/",
 "lineage": "aug/lineage.csv",
 "rule": "split parents first, then augment the training parents only; children inherit the parent's label only if label_preserving = 1"
}
```

## 2. Check every child
```bash
python scripts/augment.py check aug/ --lineage aug/lineage.csv --src train_cifs/
```
```
{
 "children": 30,
 "failed": 0,
 "failures": [],
 "min_dist_threshold_A": 0.7,
 "note": "rigid operations (rotate, swap, translate, supercell) must leave volume per atom and composition unchanged; perturbations must not push atoms closer than the threshold"
}
```

## 3. Audit a split
A test list that contains an augmented NaCl is caught:

```bash
python scripts/augment.py audit --train train_ids.csv --test test_ids.csv --lineage aug/lineage.csv
```
```
{
 "train": 4,
 "test": 2,
 "test_with_parent_in_train": 1,
 "examples": [
  "NaCl__swap1"
 ],
 "augmented_structures_in_test": 1,
 "clean": false,
 "rule": "augmented copies belong to training only; a test structure whose parent was augmented into training is leaked"
}
```
