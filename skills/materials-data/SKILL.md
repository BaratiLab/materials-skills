---
name: materials-data
description: Get and audit materials datasets before modelling. Lists the Matbench tasks with size, target and unit, downloads one through matminer to CSV, summarises a table (usable rows, duplicate formulas, element and chemical-system coverage, target distribution, mean-baseline MAE), finds duplicate formulas with conflicting labels, and filters by elements or target value. Use before training or benchmarking any composition or structure model, and when assembling a dataset from several sources. Standard library plus crystal-structure-tools; matminer only for download.
---

# Materials data

Most materials-ML disappointments start in the table: the same compound listed twice with different labels, one chemical family making up a fifth of the rows, a target in mixed units. This skill shows those problems
before a model is trained, and fetches the standard benchmark tasks so results are comparable to published ones.

## Workflow
1. **Pick or fetch the data.** `python scripts/matdata.py datasets` lists the 13 Matbench tasks (rows, target, unit, input kind). `python scripts/matdata.py fetch matbench_steels --out steels.csv` downloads one through matminer and flattens it to
   `composition,target` (structure tasks keep only the reduced formula; fetch structures with matminer if you need coordinates).
2. **Summarise.** `python scripts/matdata.py summary steels.csv --comp composition --target yield_strength`. Read `flags`: repeated formulas, a chemical system holding more than 15% of formulas (a random split will leak it), unparseable rows. `mean_baseline_mae`
   is the number any model must beat.
3. **Audit labels.** `python scripts/matdata.py audit data.csv --target y --tol 0.1` lists formulas that appear more than once with labels differing by more than the tolerance (a fraction of their mean). Average or drop them, and keep all copies of a formula in one split.
4. **Subset.** `python scripts/matdata.py filter data.csv --has Fe --only Fe,Ni,Cr --where "y>300" --out sub.csv`.
5. **Hand over** to `crystal-property-ml` (leakage-aware splits, baselines) and record the file and its summary in the pipeline ledger.

## Checks and limits
- Formulas are compared as reduced compositions, so polymorphs of one compound count as duplicates; if the label depends on structure, that is a feature of the dataset, not an error.
- The audit sees only labels in the table, not whether a measurement is right.
- Matbench sizes and units are those of the published benchmark (Dunn et al. 2020); `fetch` reports the rows actually downloaded.
- Datasets from different sources need units and conditions reconciled by hand; no tool here does that for you.

## Output
JSON for each command: dataset list, fetch report, table summary with flags, conflicting duplicates, or the filter count.
