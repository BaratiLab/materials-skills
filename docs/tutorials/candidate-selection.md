---
title: "candidate-selection"
parent: "Discover: run the project and the data"
grand_parent: Tutorials
nav_order: 5
---

# Tutorial: Candidate selection (from a ranked table to the next batch)

**Skill:** [`candidate-selection`](https://github.com/BaratiLab/materials-skills/tree/main/skills/candidate-selection) · **Paper:** none. This is a workflow skill: the last step of every discovery flow, where the survivors of the earlier stages become a short list. It is a transparent heuristic, not Bayesian optimisation; the lab's closed-loop agents ([Catalyst-Agent](https://arxiv.org/abs/2603.01311), the [agentic SLS optimiser](https://arxiv.org/abs/2608.25928)) make the same kind of choice with their own rules.

Every flow ends with more survivors than anyone can compute or make. This skill answers two questions: which candidates are not beaten on every objective (a Pareto front), and which k should be run next when you also have an uncertainty and want the batch to be diverse.

Both inputs are **real outputs from this repo**, not invented data:
- `enum_ss.csv`: 610 five-component and four-component alloy compositions enumerated by `alloy-design`, with its rule-based descriptors ([`docs/results/alloy/enum_ss.csv`](../results/alloy/enum_ss.csv)). These are rule descriptors, not measurements.
- `pipeline_labelled_pred.csv`: random-forest predictions of the experimental band gap for eight cubic binaries, with the forest's spread (`pred_std`) and the experimental gap the model never saw (`y_true`). It comes from the `crystal` flow experiment ([`docs/results/pipeline_labelled_pred.csv`](../results/pipeline_labelled_pred.csv)).

## Use cases
- **Trade-offs without weights:** the Pareto front over two or more objectives
- **The next batch of k:** exploit the best predictions or explore uncertain ones, with near-copies skipped
- **An auditable choice:** the ledger records who was picked and who was left out

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill candidate-selection
cd skills/candidate-selection
cp ../../docs/results/alloy/enum_ss.csv ../../docs/results/pipeline_labelled_pred.csv .
```
The script uses only the Python standard library.

## 1. A Pareto front over two objectives
Rank the alloys on mixing entropy (more is better) against atomic size mismatch (less is better). Front 1 holds every alloy that no other beats on both.

```bash
head -3 enum_ss.csv | cut -c1-110
```
```
composition,elements,vec,delta_pct,dX,dS_mix_R,dS_mix_J_mol_K,Tm_mix_K,density_g_cm3,mean_atomic_mass,vec_phas
CrFeMnCu,4,8.0,0.652,0.1379,1.3863,11.526,1716.9,7.844,56.581,fcc,True
CoCrFeMn,4,7.5,0.884,0.1321,1.3863,11.526,1819.5,7.82,55.428,fcc+bcc mixture,True
```

```bash
python scripts/select_batch.py pareto enum_ss.csv --id composition --max dS_mix_R --min delta_pct --out front.csv
```
```
{
 "objectives": {
  "maximise": [
   "dS_mix_R"
  ],
  "minimise": [
   "delta_pct"
  ]
 },
 "n_ranked": 610,
 "n_missing": 0,
 "missing": [],
 "front_1": [
  "CrFeMnCu",
  "CoCrFeMnCu"
 ],
 "fronts": 252
}
```

Only **two** of the 610 alloys, CrFeMnCu and CoCrFeMnCu, are not beaten: they have the lowest size mismatch among the highest-entropy compositions. There are 252 fronts in all, because the two objectives are strongly correlated. No weighting was applied, so the trade-off is shown rather than hidden. `front.csv` numbers every alloy's front for later use.

## 2. Pick a batch of five
Take the five highest-entropy alloys:

```bash
python scripts/select_batch.py pick enum_ss.csv --id composition --max dS_mix_R --k 5 --out plain.csv
```
```
{
 "objective": "max dS_mix_R",
 "kappa": null,
 "k_requested": 5,
 "k_chosen": 5,
 "batch": [
  {
   "rank": 1,
   "id": "CoCrFeMnCu",
   "score": 1.6094
  },
  {
   "rank": 2,
   "id": "CoCrFeMnNi",
   "score": 1.6094
  },
  {
   "rank": 3,
   "id": "CoFeMnNiCu",
   "score": 1.6094
  },
  {
   "rank": 4,
   "id": "CrFeMnNiCu",
   "score": 1.6094
  },
  {
   "rank": 5,
   "id": "CoCrFeNiCu",
   "score": 1.6094
  }
 ],
 "skipped_for_diversity": [],
 "n_missing": 0,
... (3 more lines)
```

All five have the same score (1.6094, which is ln 5, the entropy of a five-element equimolar mixture), so the choice among them is arbitrary, and they are near-copies: CoCrFeMnCu, CoCrFeMnNi, CoFeMnNiCu and so on differ by one element. Ask for diversity: skip any candidate within a normalised distance of 0.15 of one already chosen, measured on `vec`, `delta_pct` and `dX`:

```bash
python scripts/select_batch.py pick enum_ss.csv --id composition --max dS_mix_R --k 5 --features vec,delta_pct,dX --min-dist 0.15 --out diverse.csv
```
```
batch: ['CoCrFeMnCu', 'CoFeMnNiCu', 'CoCrFeNiCu', 'CrFeMnCuV', 'FeMnNiCuV']
skipped for diversity: 10
first three: [{'id': 'CoCrFeMnNi', 'too_close_to': 'CoCrFeMnCu'}, {'id': 'CrFeMnNiCu', 'too_close_to': 'CoCrFeMnCu'}, {'id': 'CoCrMnNiCu', 'too_close_to': 'CoCrFeMnCu'}]
```

The batch now contains alloys that differ in valence electron concentration, size mismatch and electronegativity spread, and ten near-copies were skipped, each with the name of the alloy it was too close to. Pick features that mean "different chemistry", never the target itself.

## 3. Exploit or explore with an uncertainty
`pipeline_labelled_pred.csv` has a prediction and a spread for each compound:

```bash
cat pipeline_labelled_pred.csv
```
```
composition,y_true,y_pred,pred_std
GaP,2.74,1.99677,0.69822
KBr,7.6,2.74977,3.46017
KCl,8.5,2.93413,3.96198
KF,10.3,5.865,4.78095
LiCl,9.33,2.22117,3.21349
LiF,11.7,6.06587,4.64069
NaF,10.5,6.197,4.74373
SrO,5.7,2.4173,2.51313
```

```bash
# score = value + kappa x sigma; kappa 0 exploits, a larger kappa explores
python scripts/select_batch.py pick pipeline_labelled_pred.csv --id composition --k 3 --max y_pred --sigma pred_std --kappa 0 --out b0.csv
python scripts/select_batch.py pick pipeline_labelled_pred.csv --id composition --k 3 --max y_pred --sigma pred_std --kappa 2 --out b2.csv
```
```
kappa 0.0 [('NaF', 6.197), ('LiF', 6.06587), ('KF', 5.865)]
kappa 2.0 [('NaF', 15.68446), ('KF', 15.4269), ('LiF', 15.34725)]
```

The same three are chosen either way, because the forest is most uncertain exactly where it predicts the widest gaps, so exploring and exploiting mostly agree. The only change is the order: with `--kappa 2`, KF (spread 4.78) moves above LiF (spread 4.64). Compare with the column `y_true`: the three compounds chosen (NaF, LiF, KF) are in fact the three widest-gap compounds in the table (10.5, 11.7 and 10.3 eV experimentally), although the model badly underestimates their gaps (6.2, 6.1 and 5.9 eV). The pick uses the predictions as a ranking, not as numbers. Wherever `--kappa` changes the order, the sigma term decides, which is meaningful only if sigma is calibrated: check that with [`materials-eval`](materials-eval.md) first, and with an uncalibrated sigma use `--kappa 0` and the diversity filter.

To combine objectives, run `pareto` first and `pick` on the front-1 file.

## 4. Record and gate in a project
The pick is recorded as a `batch_rank` column, and the gate drops everyone who was not chosen, keeping the reason:

```bash
python scripts/select_batch.py pick pipeline_labelled_pred.csv --id composition --k 3 --max y_pred --sigma pred_std --kappa 0 --out batch.csv > /dev/null; head -3 batch.csv
```
```
composition,y_true,y_pred,pred_std,batch_rank,ucb_score
NaF,10.5,6.197,4.74373,1,6.197
LiF,11.7,6.06587,4.64069,2,6.06587
```

```bash
python ../materials-pipeline/scripts/pipeline.py init proj --name 'wide-gap picks' --target 'band gap >= 3 eV' --modality crystal
python ../materials-pipeline/scripts/pipeline.py add proj --file pipeline_labelled_pred.csv --col composition --source 'RF predictions'
python ../materials-pipeline/scripts/pipeline.py record proj --stage select --file batch.csv --key composition --cols batch_rank
python ../materials-pipeline/scripts/pipeline.py gate proj --stage select --rule 'batch_rank>=1'
```
```
{"added": 8, "duplicates_skipped": 0, "empty_skipped": 0, "total": 8}
{"matched": 3, "unmatched": 0, "columns": ["batch_rank"]}
{"kept": 3, "dropped": 5}
```

Three candidates stay active and five are dropped. On a project that already has dropped candidates, add `--where status=active` to `pick` and `pareto` (with `--id` naming the key column) so that dropped rows are never ranked.

## What this does not do
It chooses one batch and does not learn from its results: run it again when the new results are in the table. Rows with a missing objective, sigma or feature are listed and never chosen; fix the data instead of ignoring the list.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** any CSV of candidates (`--id <column>`, `--max` and `--min` name the objective columns, `--sigma` the uncertainty column, `--features` the columns that define "different").
- **Names that are fixed:** none: every column is named on the command line.
- **In the pipeline:** In a project, this skill fills the **select** stage of the `crystal` flow (columns `batch_rank`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
