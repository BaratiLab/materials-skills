# Tutorial: TransPolymer (polymer sequences, grouped splits and baselines)

**Skill:** [`polymer-property-ml`](https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-property-ml) · **Paper:**
- Changwen Xu, Yuyang Wang, Amir Barati Farimani, *TransPolymer: a Transformer-based language model for polymer property predictions*, npj Computational Materials 9, 64 (2023), [arXiv:2209.01307](https://arxiv.org/abs/2209.01307) · code: [ChangwenXu98/TransPolymer](https://github.com/ChangwenXu98/TransPolymer)

TransPolymer pretrains a RoBERTa model on about 5M augmented PI1M polymer sequences and fine-tunes it on ten property sets. Its inputs are polymer SMILES with `*` end points, copolymer units joined by `.` and descriptors appended with `$`, cut into tokens by a regular expression over a fixed element list. This skill shows what that tokenizer can and cannot see, builds the sequences, augments the way the paper does, and makes sure a test polymer is not hiding in training. The electrolyte-like table here is **synthetic** (20 repeat units at three temperatures, target a known function of the structure).

## Use cases
- **Input checks:** tokens, unrepresentable elements, the 411-token block
- **Sequences:** 'SMILES$descriptor' and copolymer 'A.B' strings
- **Leakage-free evaluation:** polymer-grouped folds, augmentation of training folds only, an audit, fingerprint baselines

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/polymer-property-ml ~/.claude/skills/   # or: npx skills add ./ --skill polymer-property-ml
pip install rdkit numpy
cd skills/polymer-property-ml
cp -r ../../docs/tutorials/data/polymer-property-ml/. .    # the tutorial's input files
```
Inputs used below (`electrolyte.csv`, `train.csv`, `test.csv`) are in [`docs/tutorials/data/polymer-property-ml/`](data/polymer-property-ml/).

## 1. What the tokenizer sees
```bash
python scripts/transpolymer.py tokenize '*CC(*)c1ccccc1$300'
```
```
{
 "tokens": [
  "*",
  "C",
  "C",
  "(",
  "*",
  ")",
  "c",
  "1",
  "c",
  "c",
  "c",
  "c",
  "c",
  "1",
  "$",
  "300"
 ],
 "n_tokens": 16,
 "n_with_special": 18,
 "fits_block_411": true,
 "dropped_characters": [],
 "bracket_atoms_not_in_vocabulary": [],
 "lossless": true
}
```

An element outside the vocabulary is flagged rather than silently split:

```bash
python scripts/transpolymer.py tokenize '*CC[Pt]C*'  # output trimmed to the keys shown
```
```
{
 "tokens": [
  "*",
  "C",
  "C",
  "[",
  "P",
  "]",
  "C",
  "*"
 ],
 "dropped_characters": [
  "t"
 ],
 "bracket_atoms_not_in_vocabulary": [
  "Pt"
 ],
 "lossless": false
}
```

## 2. Look at the data
```bash
python scripts/transpolymer.py summary electrolyte.csv --smiles smiles --target value
```
```
{
 "rows": 60,
 "invalid_smiles": 0,
 "distinct_polymers": 20,
 "rows_per_polymer_max": 3,
 "polymers_with_repeats": 20,
 "tokens_max": 18,
 "tokens_mean": 12.2,
 "rows_over_block_411": 0,
 "rows_with_untokenizable_characters": 0,
 "target": {
  "n": 60,
  "mean": -5.1175,
  "std": 0.7186,
  "min": -6.6,
  "max": -3.7,
  "mean_baseline_mae": 0.5958
 },
 "warning": "the same polymer occurs in several rows: split by polymer (`split`), or a random split leaks"
}
```

## 3. Build sequences
```bash
python scripts/transpolymer.py sequence electrolyte.csv --smiles smiles --desc temperature --target value --out seq.csv
```
```
{
 "rows": 60,
 "over_block": 0,
 "lossy": 0,
 "example": "*CC*$300",
 "out": "seq.csv"
}
```

## 4. Split by polymer, then augment the training folds
```bash
python scripts/transpolymer.py split electrolyte.csv --smiles smiles --k 5 --out folds.csv
```
```
{
 "k": 5,
 "rows": 60,
 "distinct_polymers": 20,
 "fold_sizes": [
  12,
  12,
  12,
  12,
  12
 ],
 "random_split_leaky_test_rows": 54,
 "random_split_leaky_fraction": 0.9,
 "note": "augment only the training folds, after splitting; augmenting first puts rotations of a test polymer into training",
 "out": "folds.csv"
}
```

Take fold 0 as the test set (`train.csv`, `test.csv`), augment the training rows only, and audit:

```bash
python scripts/transpolymer.py augment train.csv --smiles smiles --n 5 --out train_aug.csv
```
```
{
 "rows_in": 48,
 "rows_out": 231,
 "max_per_polymer": 5,
 "out": "train_aug.csv"
}
```
```bash
python scripts/transpolymer.py audit train_aug.csv test.csv --smiles smiles
```
```
{
 "train_polymers": 16,
 "test_rows": 12,
 "test_rows_with_polymer_in_train": 0,
 "shared_polymers": 0,
 "examples": [],
 "clean": true
}
```

## 5. Baselines on the same folds
```bash
python scripts/transpolymer.py baseline electrolyte.csv --smiles smiles --target value --desc temperature --k 5
```
```
{
 "target": "value",
 "rows": 60,
 "folds": 5,
 "grouping": "canonical polymer",
 "features": "Morgan counts r=2, 1024 bits + temperature",
 "cv": {
  "mean": {
   "mae": 0.6042,
   "rmse": 0.732,
   "r2": -0.0378
  },
  "ridge": {
   "mae": 0.2476,
   "rmse": 0.3058,
   "r2": 0.8189
  },
  "knn": {
   "mae": 0.4553,
   "rmse": 0.5471,
   "r2": 0.4203
  }
 },
 "best": "ridge",
 "beats_mean": true,
 "note": "TransPolymer must beat these on the same folds; report R2 and RMSE as the paper does"
}
```

Fine-tune TransPolymer (`Downstream.py` in its repository) on the same polymer-grouped folds and report RMSE and R2 beside these numbers.

## Limits
- Augment after splitting; rotations of one polymer are the same polymer.
- The upstream fine-tuning splits rows, not polymers; on sets with repeated polymers, compare with a grouped split before quoting a number.
- Repeat-unit SMILES ignore molecular weight, tacticity and processing.
