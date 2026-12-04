---
name: polymer-property-ml
description: Prepare and check data for TransPolymer-style polymer property prediction. Tokenizes polymer SMILES with TransPolymer's chemistry-aware regex, builds 'SMILES$descriptor' sequences and copolymer 'A.B' inputs, augments by atom rotation, splits by canonical polymer with a leakage audit, and runs fingerprint baselines. Use for polymer electrolyte conductivity, band gap, dielectric, refractive index or OPV efficiency models. RDKit, numpy.
---

# Polymer property learning (TransPolymer)

TransPolymer (Xu, Wang, Barati Farimani, npj Comput. Mater. 9, 64 (2023); arXiv 2209.01307; code at ChangwenXu98/TransPolymer) is a RoBERTa model pretrained by masked language
modelling on about 5M augmented PI1M polymer sequences and fine-tuned on ten property sets (`python scripts/transpolymer.py benchmarks`). Its inputs are polymer SMILES with `*`
end points, copolymer units joined by `.`, and process or composition descriptors appended with `$`, tokenized by a regular expression over a fixed element list. The model and its
checkpoints stay in that repository. This skill handles what decides whether a fine-tuning result means anything: what the tokenizer can see, how sequences are built, when
augmentation is applied, and whether a test polymer also sits in training.

## Workflow
1. **Validate units first** with `polymer-design check` (exactly two `*`, one fragment).
2. **Look at the data.** `python scripts/transpolymer.py summary data.csv --smiles smiles --target value` counts rows, distinct canonical polymers and repeats, token lengths against
   the 411-token fine-tuning block (`config_finetune.yaml`; pretraining uses 175), characters the tokenizer cannot represent, and the mean-baseline MAE. Repeats (one polymer at several temperatures or salt loadings, as in PE-I and PE-II) mean a random split leaks.
3. **Check the vocabulary.** `tokenize "<SMILES>"` shows the tokens. The regex knows a fixed element list (organic elements, halogens, Li, Na, Mg, Al, K, Ca, Co, Zn, Fe, Ni, Si, Sn and a few more);
   `[Pt]`, `[Ti]` or `[Cu]` are flagged because they split into wrong tokens. Drop such rows or extend the tokenizer, and say which.
4. **Build sequences.** `sequence data.csv --smiles smiles --desc temperature --desc concentration --target value --out seq.csv` writes `SMILES$300$1.5`; for copolymers add
   `--smiles2 smiles_2 --fraction comonomer_pct` to get `A.B` unless the fraction is 100. Rows over the block are counted; they get truncated in training.
5. **Split by polymer, then augment.** `split data.csv --k 5 --out folds.csv` assigns folds by canonical SMILES and reports how many test rows a random split would leak.
   Augment only the training folds: `augment train.csv --n 5 --out train_aug.csv` writes atom-rotated non-canonical SMILES (TransPolymer's method, original first). Then
   `audit train_aug.csv test.csv` must report `clean: true`.
6. **Set the bar.** `baseline data.csv --target value --desc temperature --k 5` runs mean, ridge and k-NN on Morgan count fingerprints with the same polymer-grouped folds.
   Fine-tune TransPolymer on those folds and report its RMSE and R2 next to the baselines.

## Checks and limits
- Augment after splitting, never before; rotations of one polymer are the same polymer.
- The upstream fine-tuning code uses a row-level KFold. On sets with repeated polymers, compare it with a polymer-grouped split before quoting a number.
- Descriptor values become text tokens; units and precision must be identical across rows (300 and 300.0 tokenise differently).
- Repeat-unit SMILES ignore molecular weight, tacticity, sequence and processing; they bound what any SMILES model can learn.
- Hypothetical PI1M polymers used for pretraining are not synthesised; pretraining helps representations, not validity.

## Output format
```
Data: rows, distinct polymers, repeats, token lengths, untokenizable rows (and what was done)
Split: k, grouping, random-split leakage avoided, audit result
Baselines (mean, ridge, k-NN): MAE, RMSE, R2 per fold set; TransPolymer on the same folds
Limits that apply
```
