---
name: crystal-property-ml
description: Train and score composition-based materials property baselines with Magpie-style features (115 columns) and leakage-free splits grouped by chemical system. Compares a random forest, gradient boosting, ridge and k-NN against the mean baseline, reports MAE, RMSE, R2 and Spearman, gives per-prediction uncertainty and flags queries already in the training set. Use for band gap, formation energy, yield strength or any property predicted from a formula, and before trusting a pretrained model (Crystal Twins, MatInFormer, AlloyBERT, a text-to-band-gap encoder). Needs numpy; scikit-learn for rf and gbm.
---

# Crystal and alloy property baselines

The "property" stage of the materials pipeline and the sanity check for the lab's learned models: Crystal Twins, MatInFormer, AlloyBERT, the
band-gap language-model encoders and Orbital GCN all report error on a split. This skill sets the number they must beat, on a split that
cannot leak, from the formula alone. It does not reproduce those models.

## Workflow
1. **Get the table.** A CSV with a `composition` column (formula strings such as `Fe2O3`, `Cu0.8Zn0.2`) and a numeric target. Public starting points are the Matbench
   `matbench_expt_gap` (4604 experimental band gaps) and `matbench_steels` (312 yield strengths); `materials-data` fetches them.
2. **Split by chemical system, not at random.**
   ```bash
   python scripts/matml.py split data.csv --group chemsys --out splits/        # train / valid / test, plus split.json with the leakage count
   python scripts/matml.py leakage splits/train.csv splits/test.csv            # shared formulas and chemical systems
   ```
   A random split puts Fe-O compounds on both sides and rewards memorising a chemistry; a `chemsys` split does not. The skill warns when the data has too few groups
   to fill the sets (alloys often do): then use `--group none` and say so.
3. **Evaluate against baselines.**
   ```bash
   python scripts/matml.py evaluate splits/train.csv splits/test.csv --target gap_expt --model rf --out pred.csv
   python scripts/matml.py cv data.csv --target gap_expt --model rf --folds 5 --group chemsys     # matbench-style fold mean and sd
   ```
   The report always includes the mean baseline and k-NN and ends with a verdict. `pred.csv` carries the random-forest tree spread as `pred_std`.
4. **Predict candidates.**
   ```bash
   python scripts/matml.py predict data.csv candidates.csv --target gap_expt --model rf --out cand_pred.csv --exclude-self
   ```
   Adds `<target>_pred`, `<target>_pred_std` and `in_train` (the formula is in the training data: a lookup, not a prediction).
   Record the columns with `materials-pipeline record`.
5. **Report with the checks below.**

## Checks and limits
- Always quote the mean-baseline MAE next to the model's. On `matbench_expt_gap` that baseline is about 1.14 eV; on `matbench_steels` about 230 MPa.
- Random-fold and chemical-system-fold errors differ; say which you used. The grouped one is the honest estimate for new chemistries.
- Features are composition only. They cannot tell polymorphs apart (graphite vs diamond) or capture processing (heat treatment) and are not structure-aware like Crystal Twins or MatInFormer.
- Tree spread is a spread, not a calibrated interval. A prediction for an element the training set never saw is an extrapolation whatever its `pred_std` says.
- A model trained on a few hundred alloys has a wide error bar: use it to rank, then measure.

## Output format
```
Data: n, target, split (group, seed), leakage count
Table: mean baseline, k-NN, model: MAE, RMSE, R2, Spearman (test or CV mean +/- sd)
Verdict on the baselines; candidates with prediction, spread and in_train flag
```

## References
- `references/elements.json`: element properties behind the features (shared with `crystal-structure-tools`).
