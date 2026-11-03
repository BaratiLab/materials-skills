---
name: materials-eval
description: Evaluate materials property models and crystal or composition generators without fooling yourself. Reports MAE, RMSE, R2 and Spearman against the mean baseline and per group, runs a paired bootstrap on two models over the same rows, and scores a generator for parseability, charge plausibility, uniqueness, novelty against a training set, element coverage and diversity, and a folder of generated CIFs for structural validity. Use before claiming one model or generator beats another, or that generated materials are new. Needs numpy; formula and CIF checks use crystal-structure-tools.
---

# Materials evaluation

Materials papers are full of comparisons that do not survive a second look: a regressor that beats a baseline computed on the test set, a "novel" generator that returns the training set, an improvement of 0.01 eV inside the noise.
This skill makes the honest version cheap.

## Workflow
1. **Regression.** `python scripts/mateval.py metrics preds.csv --true y --pred yhat --group chemsys --train-mean 1.23`. Always pass the *training* mean; without it the baseline uses the test mean and is flattering (the output says so). Read `skill_vs_baseline` (1 − MAE/MAE_mean) and the per-group table, since averages hide groups the model fails on.
2. **Two models.** `python scripts/mateval.py compare preds.csv --true y --a rf --b gbm`. The verdict is only "better" when the 95% bootstrap interval of the paired MAE difference excludes zero. Rows from the same chemical system are not independent, so treat the interval as a lower bound on uncertainty.
3. **Generators.** `python scripts/mateval.py generator gen.csv --col composition --train train.csv`. Report parseable, valid (charge-plausible where that applies), unique among valid, and novel among unique. Novelty is exact reduced formula, so a polymorph of a known compound counts as known.
4. **Generated structures.** `python scripts/mateval.py cifs out_dir/ --train-formulas formulas.txt` counts readable files, structurally valid ones (no overlapping atoms, sensible density, parseable symmetry), unique formula-volume pairs and the failure reasons.
5. **Report** the numbers with the split used (random, chemical-system, time). If a number came from a random split of data with near-duplicates, say that it measures interpolation.

## Checks and limits
- A good composition check does not make a stable material. Stability needs energies (mlip-relaxation, DFT) and a convex hull; this skill does not claim it.
- Diversity is a composition-space distance; structural diversity needs structure fingerprints that are not computed here.
- The bootstrap assumes exchangeable rows. For grouped or temporal data, resample groups yourself and compare.
- Pass-through errors are explicit: a missing column, fewer than three rows or an empty generator list raises instead of returning a number.

## Output
JSON with the metric table, the baseline and its source, the comparison verdict with interval, or the generator and CIF rates with failure reasons.
