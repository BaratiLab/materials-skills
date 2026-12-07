---
title: "polymer-property-ml"
parent: "Discover: polymers and CO2 solvents"
grand_parent: Tutorials
nav_order: 2
---

# Tutorial: TransPolymer (polymer sequences, grouped splits and baselines)

**Skill:** [`polymer-property-ml`](https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-property-ml) · **Paper:**
- Changwen Xu, Yuyang Wang, Amir Barati Farimani, *TransPolymer: a Transformer-based language model for polymer property predictions*, npj Computational Materials 9, 64 (2023), [arXiv:2209.01307](https://arxiv.org/abs/2209.01307) · code and data: [ChangwenXu98/TransPolymer](https://github.com/ChangwenXu98/TransPolymer) (MIT)

TransPolymer pretrains a RoBERTa model on about 5M augmented PI1M polymer sequences and fine-tunes it on ten property sets. Its inputs are polymer SMILES with `*` end points, copolymer units joined by `.` and descriptors appended with `$`, cut into tokens by a regular expression over a fixed element list. This skill shows what that tokenizer can and cannot see, builds the sequences, augments the way the paper does, and makes sure a test polymer is not hiding in training.

The data are **real**: the `Egc` benchmark from the TransPolymer repository, 3,380 polymers with a chain band gap in eV (originally from Kuenneth et al., *Patterns* 2021). The file is downloaded when you run the commands; the tutorial ships no data of its own. The tokenizer examples in step 1 are two typed strings.

## Use cases
- **Input checks:** tokens, unrepresentable elements, the 411-token block
- **Sequences:** 'SMILES$descriptor' and copolymer 'A.B' strings
- **Leakage-free evaluation:** polymer-grouped folds, augmentation of training folds only, an audit, fingerprint baselines

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill polymer-property-ml
pip install rdkit numpy
cd skills/polymer-property-ml
curl -L https://media.githubusercontent.com/media/ChangwenXu98/TransPolymer/master/data/Egc.csv -o Egc.csv      # git LFS file, so use the media URL
```

## 1. What the tokenizer sees

```bash
python scripts/transpolymer.py tokenize '*CC(*)c1ccccc1'      # tokens joined, key fields
```
```
* C C ( * ) c 1 c c c c c 1
{'n_tokens': 14, 'fits_block_411': True, 'dropped_characters': [], 'bracket_atoms_not_in_vocabulary': [], 'lossless': True}
```

An element outside the vocabulary is flagged rather than silently split:

```bash
python scripts/transpolymer.py tokenize '*CC[Pt]C*'      # tokens joined, key fields
```
```
* C C [ P ] C *
{'dropped_characters': ['t'], 'bracket_atoms_not_in_vocabulary': ['Pt'], 'lossless': False}
```

## 2. Look at the data

```bash
python scripts/transpolymer.py summary Egc.csv --smiles smiles --target value
```
```
{
 "rows": 3380,
 "invalid_smiles": 0,
 "distinct_polymers": 3380,
 "rows_per_polymer_max": 1,
 "polymers_with_repeats": 0,
 "tokens_max": 125,
 "tokens_mean": 36.8,
 "rows_over_block_411": 0,
 "rows_with_untokenizable_characters": 0,
 "target": {
  "n": 3380,
  "mean": 4.5248,
  "std": 1.5629,
  "min": 0.0205,
  "max": 9.8627,
  "mean_baseline_mae": 1.3265
 }
}
```

All 3,380 SMILES parse and every polymer occurs once, so a random split of this table would not leak a polymer into the test set. The longest sequence is 125 tokens, far inside the 411-token block. The mean-baseline MAE of 1.33 eV is the error any model must beat. (Tables with repeated polymers, such as the electrolyte conductivity sets that repeat each polymer at several compositions and temperatures, are where `random_split_leaky_fraction` becomes large; there `split` is essential.)

## 3. Build sequences
Without descriptors a sequence is the SMILES; `--desc column` appends columns joined by `$`, and `--smiles2` with `--fraction` builds copolymer strings:

```bash
python scripts/transpolymer.py sequence Egc.csv --smiles smiles --target value --out seq.csv; head -3 seq.csv
```
```
{
 "rows": 3380,
 "over_block": 0,
 "lossy": 0,
 "example": "*C*",
 "out": "seq.csv"
}
sequence,value,n_tokens,fits_block,lossless
*C*,6.8972,5,1,1
*CC(*)C,6.5196,9,1,1
```

## 4. Split by polymer, then augment the training folds

```bash
python scripts/transpolymer.py split Egc.csv --smiles smiles --k 5 --out folds.csv      # key fields
```
```
{'k': 5, 'rows': 3380, 'distinct_polymers': 3380, 'fold_sizes': [676, 676, 676, 676, 676], 'random_split_leaky_test_rows': 0}
```

Take fold 0 as the test set, augment the training rows only (atom-rotation SMILES, up to 5 per polymer), and audit that no test polymer is in the augmented training table:

```bash
head -1 folds.csv > train.csv; awk -F, 'NR>1 && $NF!=0' folds.csv >> train.csv; head -1 folds.csv > test.csv; awk -F, 'NR>1 && $NF==0' folds.csv >> test.csv; wc -l train.csv test.csv
```
```
    2705 train.csv
     677 test.csv
    3382 total
```

```bash
python scripts/transpolymer.py augment train.csv --smiles smiles --n 5 --out train_aug.csv
```
```
{
 "rows_in": 2704,
 "rows_out": 13511,
 "max_per_polymer": 5,
 "out": "train_aug.csv"
}
```

```bash
python scripts/transpolymer.py audit train_aug.csv test.csv --smiles smiles
```
```
{
 "train_polymers": 2704,
 "test_rows": 676,
 "test_rows_with_polymer_in_train": 0,
 "shared_polymers": 0,
 "examples": [],
 "clean": true
}
```

Augmentation turned 2,704 training rows into 13,511 and the audit finds no test polymer among them. Augmenting before the split would have put rotated copies of test polymers into training.

## 5. Baselines on the same folds

```bash
python scripts/transpolymer.py baseline Egc.csv --smiles smiles --target value --k 5
```
```
{
 "target": "value",
 "rows": 3380,
 "folds": 5,
 "grouping": "canonical polymer",
 "features": "Morgan counts r=2, 1024 bits",
 "cv": {
  "mean": {
   "mae": 1.3284,
   "rmse": 1.5653,
   "r2": -0.0031
  },
  "ridge": {
   "mae": 0.5882,
   "rmse": 0.8702,
   "r2": 0.69
  },
  "knn": {
   "mae": 0.6774,
   "rmse": 1.0622,
   "r2": 0.5381
  }
 },
 "best": "ridge",
 "beats_mean": true,
 "note": "TransPolymer must beat these on the same folds; report R2 and RMSE as the paper does"
}
```

Predicting the mean has R2 of about 0; ridge regression on Morgan count fingerprints reaches R2 0.69 with MAE 0.59 eV, and k-NN is worse (MAE 0.68). TransPolymer has to beat the ridge numbers on the same polymer-grouped folds to show it learned something a linear model of substructure counts does not.

Fine-tune TransPolymer (`Downstream.py` in its repository) on the same folds and report RMSE and R2 beside these numbers; this repository does not run the transformer.

## Limits
- Augment after splitting; rotations of one polymer are the same polymer.
- The upstream fine-tuning splits rows, not polymers; on sets with repeated polymers, compare with a grouped split before quoting a number.
- Repeat-unit SMILES ignore molecular weight, tacticity and processing.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a CSV with a SMILES column and a target (`--smiles <column> --target <column>`), descriptor columns appended with `--desc <column>`.
- **Names that are fixed:** `--smiles` defaults to `smiles`; polymer SMILES carry `*` end points.
- **In the pipeline:** In a project, this skill fills the **predict** stage of the `polymer` flow (columns `pred_value`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
