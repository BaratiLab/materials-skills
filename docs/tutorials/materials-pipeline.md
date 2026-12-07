---
title: "materials-pipeline"
parent: "Discover: run the project and the data"
grand_parent: Tutorials
nav_order: 1
---

# Tutorial: Materials pipeline (one table, one ledger, honest gates)

**Skill:** [`materials-pipeline`](https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-pipeline) · **Paper:** none. This is the workflow skill that ties the suite together. The lab's agents ([Catalyst-Agent](https://arxiv.org/abs/2603.01311), and the [Materials Knowledge Navigation Agent](https://arxiv.org/abs/2602.11123)) each run a chain of tools; this skill keeps the state of such a chain in files, so a result can be reproduced and audited.

The other 28 skills each answer one question. A project needs to know which candidates are still alive, which skill ran on them with which settings, and why the others were dropped. The pipeline is that bookkeeping: it computes nothing about materials, and every number in its table comes from another skill's script.

The tutorial has two parts. Part A builds a small project from scratch on **real outputs of this repo**: the 610 alloy compositions enumerated by `alloy-design` ([`docs/results/alloy/enum_ss.csv`](../results/alloy/enum_ss.csv), rule-based descriptors, not measurements). Part B reads a finished project recorded from the `crystal` flow, with real MACE-MP-0 relaxations and random-forest predictions ([`docs/results/project_cubic_binaries/`](../results/project_cubic_binaries/)). No synthetic data is used.

## Use cases
- **A project record:** one candidates table, an append-only ledger and a stage flow for each kind of problem
- **Gates that remember why:** failing candidates are dropped with the rule and value stored; a missing value fails the rule
- **Blocked advancing:** a stage cannot be left until its required columns exist for every active candidate
- **A report:** funnel, shortlist, drop reasons, the whole ledger and the caveats
- **The trust ladder:** which skills check the tools underneath each number

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill materials-pipeline
cd skills/materials-pipeline
cp ../../docs/results/alloy/enum_ss.csv grid.csv      # the alloy grid used in part A
```
The script uses only the Python standard library.

## 1. The flows and the ladder
There are nine flows: eight find candidates (`crystal`, `alloy`, `process`, `catalyst`, `framework`, `membrane`, `polymer`, `solvent`) and one (`simulator`) checks a simulator. Print the one you need:

```bash
python scripts/pipeline.py stages alloy
```
```

alloy:
  1. scope     -> materials-literature-rag, materials-data
       State the application, the property window and the element palette.
  2. generate  -> alloy-design
       Enumerate compositions on a grid, with element bounds and a step.
  3. triage    -> alloy-design
       Screen with the valence-electron-concentration, size-mismatch and entropy rules (necessary conditions only).
  4. predict   -> crystal-property-ml, materials-eval
       Predict the property with a model trained on a chemical-system split; compare to the baseline.
  5. process   -> additive-manufacturing
       Check that the alloy can be printed or cast in a defect-free window.
  6. select    -> candidate-selection
       Rank the printable alloys on the property and choose the next batch to make.
  7. report    -> materials-literature-rag
       Write the shortlist with provenance and caveats.
```

Each stage names the skills that run it. The flows find candidates; the **trust ladder** says what to check under the numbers, from inputs up to models:

```bash
python scripts/pipeline.py checks
```
```
Trust ladder, from the inputs up to the models:
  1. inputs               -> simulation-input-lint
       Are the DFT, MD and G-code inputs consistent with the task before anything runs?
  2. functional           -> xc-functional-check
       Does the exchange-correlation functional obey the exact constraints, and does it beat its baseline on every benchmark split?
  3. force field          -> mlff-md-stability, mlip-relaxation
       Is the potential named, and does a machine-learned one stay stable in MD, not only accurate on forces?
  4. simulated properties -> water-model-validation, thermal-transport-md, ion-nanoconfinement, polymer-md, phase-field
       Do MD and continuum results match experiment or theory, with units and finite-size corrections right?
  5. data                 -> materials-data, crystal-augmentation
       Are there duplicate labels, and do augmented copies stay with their parent?
  6. models               -> materials-eval, crystal-property-ml, crystal-text, adsorption-energy-ml, polymer-property-ml, ionic-liquid-co2
       Is the split grouped the way the model will be used, is there a baseline, and does the gain survive a paired test?
```

Before a gate trusts a column, say which rung backs it; a rung you skipped goes in the report's caveats.

## Part A. A project from scratch
### 2. Start the project and add the candidates

```bash
python scripts/pipeline.py init hea/ --name 'HEA screen' --target 'high-entropy single solid solution' --modality alloy
python scripts/pipeline.py add hea/ --file grid.csv --col composition --source 'alloy.py enumerate'
```
```
{"name": "HEA screen", "target": "high-entropy single solid solution", "modality": "alloy", "stage": "scope", "created": "2026-12-07"}
{"added": 610, "duplicates_skipped": 0, "empty_skipped": 0, "total": 610}
```

The project is three files in `hea/`: `project.json`, `candidates.csv` (one row per candidate, ids C0001 and up) and `ledger.jsonl`. Duplicate and empty rows are skipped and counted. Move through the first stages, which need nothing recorded:

```bash
python scripts/pipeline.py advance hea/
python scripts/pipeline.py advance hea/
```
```
{"from": "scope", "to": "generate", "skills": ["alloy-design"]}
{"from": "generate", "to": "triage", "skills": ["alloy-design"]}
```

### 3. Record a stage's output, then gate
`alloy-design` produced size mismatch (`delta_pct`) and mixing entropy (`dS_mix_R`, in units of R) for every composition. Bring them in with `record`, which matches rows by composition, then drop what fails the rules:

```bash
python scripts/pipeline.py record hea/ --stage triage --file grid.csv --key composition --cols vec,delta_pct,dS_mix_R
```
```
{"matched": 610, "unmatched": 0, "columns": ["dS_mix_R", "delta_pct", "vec"]}
```

```bash
python scripts/pipeline.py gate hea/ --stage triage --rule 'delta_pct<=6.6' --rule 'dS_mix_R>=1.5'
```
```
{"kept": 360, "dropped": 250}
```

Two rules: the size mismatch must be at most 6.6% (the Zhang rule) and the mixing entropy at least 1.5 R (the usual "high entropy" threshold). 360 survive and 250 are dropped. The rules are necessary conditions, not proof of a single phase, and the report should say so. A candidate with a missing value fails a rule, so absence of evidence never passes. The reason is stored on the dropped row:

```bash
grep -h dropped hea/candidates.csv | head -2 | cut -d, -f1,3,5,6,7
```
```
id,representation,status,dropped_at,drop_reason
C0001,CrFeMnCu,dropped,triage,dS_mix_R=1.3863 fails dS_mix_R>=1.5
```

### 4. The ledger
Every command appends one line to `ledger.jsonl`:

```bash
tail -3 hea/ledger.jsonl
```
```
{"t": "2026-12-07T17:48:57", "event": "advance", "from": "generate", "to": "triage"}
{"t": "2026-12-07T17:48:57", "event": "record", "stage": "triage", "file": "grid.csv", "matched": 610, "unmatched": 0, "columns": ["dS_mix_R", "delta_pct", "vec"]}
{"t": "2026-12-07T17:48:57", "event": "gate", "stage": "triage", "rules": ["delta_pct<=6.6", "dS_mix_R>=1.5"], "kept": 360, "dropped": 250}
```

### 5. Settings that belong to the whole project
Some values are not per candidate, such as a cutoff, a calculator or a k-point spacing. `record-all` copies a project-level JSON onto every active candidate and notes in the ledger that it is not per candidate:

```bash
echo '{"encut_eV": 520, "kpoint_spacing_1_per_A": 0.25}' > settings.json
python scripts/pipeline.py record-all hea/ --stage triage --from-json settings.json --cols encut_eV,kpoint_spacing_1_per_A --note 'same settings for every candidate'
```
```
{"candidates": 360, "columns": ["encut_eV", "kpoint_spacing_1_per_A"], "note": "same settings for every candidate"}
```

(The two settings are example values here; in a real project they come from the converged values that `simulation-input-lint` reports.)

### 6. You cannot skip a stage
The next stage is `predict`. Moving into it is allowed, but leaving it is not until every active candidate has a `pred_value`:

```bash
python scripts/pipeline.py advance hea/
python scripts/pipeline.py advance hea/
```
```
{"from": "triage", "to": "predict", "skills": ["crystal-property-ml", "materials-eval"]}
error: cannot leave 'predict': columns missing for pred_value (360 candidates, e.g. C0005, C0008, C0009)
```

```bash
python scripts/pipeline.py status hea/      # shown in short
```
```
predict | 360 active | dropped: {'triage': 250}
missing_for_advance: ['C0005', 'C0008', 'C0009'] ...
run: ['crystal-property-ml', 'materials-eval'] - Predict the property with a model trained on a chemical-system split; compare to the baseline.
```

The second `advance` is refused with the number of candidates and the first few ids, and `status` shows what to run next: `crystal-property-ml` and `materials-eval` to predict the property, the step the [`crystal-property-ml`](crystal-property-ml.md) and [`materials-eval`](materials-eval.md) tutorials walk through. This is what keeps an agent from reporting a shortlist whose key column was never computed.

## Part B. A finished project
`docs/results/project_cubic_binaries/` is the whole `crystal` flow for one question, "which cubic binaries are wide-gap (experimental gap of at least 3 eV)?": 23 rock-salt and zincblende binaries built with `crystal-structure-tools`, validated, relaxed with MACE-MP-0, and their gaps predicted by a random forest trained on Matbench `expt_gap` with the candidates removed from the training table. [`experiments/06_pipeline_crystal_project.sh`](../../experiments/06_pipeline_crystal_project.sh) reproduces it, and `transcript.txt` in that folder is the recorded command log. The same bookkeeping commands as above, plus `collect` for the skills' per-candidate JSON output, ran it.

```bash
python scripts/pipeline.py report cb/ --top 5 --by pred_value --out report.md      # the first part of report.md
```
```
# Wide-gap cubic binaries

- Target: experimental band gap >= 3 eV
- Modality: crystal
- Stage reached: **report**
- Candidates: 23 total, 4 active

## Funnel

| Stage | Dropped here | Gate rules |
|---|---|---|
| scope | 0 | - |
| generate | 0 | - |
| triage | 0 | density_g_cm3>=1.5; valid_structure==True |
| relax | 0 | - |
| stability | 0 | - |
| predict | 19 | pred_value>=3.0 |
| select | 0 | - |
| report | 0 | - |

## Top 4 active candidates (by pred_value)

| id | representation | a_relaxed_A | a_seed | density_g_cm3 | energy_per_atom_eV | gap_expt_pred_std | pred_value |
|---|---|---|---|---|---|---|---|
| C0011 | MgO | 4.25191 | 4.212 | 3.095 | -5.982763 | 4.0182 | 3.9434 |
| C0003 | KF | 5.41512 | 5.347 | 2.18 | -4.195107 | 4.781 | 5.865 |
| C0001 | LiF | 4.07239 | 4.026 | 2.281 | -4.834456 | 4.6407 | 6.0659 |
| C0002 | NaF | 4.68758 | 4.634 | 2.421 | -4.314803 | 4.7437 | 6.197 |

## Why candidates were dropped (first 10)

- C0004 at predict: pred_value=2.2212 fails pred_value>=3.0
```

- **The funnel** shows where candidates left: all 23 passed the structure checks and 19 failed the prediction gate `pred_value>=3.0`. (The `stability` and `select` stages were not run in this project, so their rows are empty.)
- **The shortlist** is four rock-salt compounds, and its columns come from three different skills: `density_g_cm3` from structure validation, `a_relaxed_A` and `energy_per_atom_eV` from the relaxation, `pred_value` from the forest.
- **Drop reasons** are listed one by one, with the value that failed.

Read the shortlist against the data the forest never saw. In `docs/results/pipeline_labelled_pred.csv` the experimental gaps of the same compounds are listed beside the predictions: NaF 10.5 eV experimental against 6.2 predicted, LiF 11.7 against 6.1, KF 10.3 against 5.9. The shortlist found the right compounds but the predicted values are far too low, and the forest also dropped compounds such as KCl (8.5 eV experimentally, 2.9 predicted). That is why the report ends with a caveat and why the trust ladder exists.

## 7. Write the report

```bash
python scripts/pipeline.py report hea/ --top 10 --by dS_mix_R --out report.md      # the first lines of report.md
```
```
# HEA screen

- Target: high-entropy single solid solution
- Modality: alloy
- Stage reached: **predict**
- Candidates: 610 total, 360 active

## Funnel

| Stage | Dropped here | Gate rules |
|---|---|---|
| scope | 0 | - |
| generate | 0 | - |
| triage | 250 | delta_pct<=6.6; dS_mix_R>=1.5 |
```

`report` writes the funnel, the top candidates by the column you name, the drop reasons, the whole ledger and the caveats: screening rules, machine-learned predictions and universal-potential energies are filters, not evidence, so confirm the top candidates with DFT and experiment.

## What this does not do
The pipeline tracks and gates; it computes nothing. Gates are only as good as the rules, so say in the report which rules are necessary conditions and which are filters. Column names are the contract between skills (`density_g_cm3`, `vec`, `delta_pct`, `energy_per_atom_eV`, `e_ads_eV`, `pred_value` and the others `pipeline.py status` asks for); rename on the way in with `--rename` rather than editing the table by hand.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** any CSV of candidates with one identifying column (`add --file cands.csv --col <that column>`), and any CSV or JSON a skill wrote (`record --key <column>` or `collect --fields ...`).
- **Names that are fixed:** the stage requirements printed by `pipeline.py status` (for example `pred_value` before the predict stage can be left). Rename on the way in with `record --rename your_column=pipeline_column` and do not edit the table by hand.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
