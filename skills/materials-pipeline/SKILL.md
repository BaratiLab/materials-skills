---
name: materials-pipeline
description: Orchestrate a materials-discovery project across the suite. Keeps one candidates table and an append-only ledger, defines the stage flow for crystals, alloys, processes, catalysts and porous materials, applies numeric gates that record why each candidate was dropped, blocks advancing until required columns exist, and writes a report with funnel, shortlist, provenance and caveats. Use whenever a task spans more than one materials skill, or when a result must be reproducible and auditable. Standard library only.
---

# Materials pipeline

The other skills each answer one question. A project needs to know which candidates are still alive, which skill ran on them with which settings, and why the others were dropped. This skill is that bookkeeping, with five flows:

| Flow | Stages |
|---|---|
| `crystal` | scope, generate, triage, relax, predict, report |
| `alloy` | scope, generate, triage, predict, process, report |
| `process` | scope, generate, triage, validate, report |
| `catalyst` | scope, generate, relax, adsorb, validate, report |
| `porous` | scope, generate, triage, pores, validate, report |

`python scripts/pipeline.py stages <flow>` prints each stage with the skills that run it and what to do.

## Workflow
1. `python scripts/pipeline.py init proj/ --name "HEA screen" --target "bcc, VEC < 6.87" --modality alloy`
2. `python scripts/pipeline.py add proj/ --file grid.csv --col composition --source "alloy.py enumerate"`: duplicates and empty rows are skipped and counted.
3. Run the stage's skill, then bring its output back with `record` (per-candidate CSV, matched by formula or id; `--rename` fixes column names) or `record-all` (one JSON of project-level values such as a calculator setting, noted in the ledger as not per-candidate).
4. `gate proj/ --stage triage --rule "vec>=6.87" --rule "delta_pct<=6.6"`. Failing candidates are dropped with the reason stored; a missing value fails the rule, so absence of evidence never passes.
5. `status proj/` shows the funnel, what is missing to leave the stage and the next skill; `advance proj/` moves on only when the stage's required columns exist for every active candidate.
6. `report proj/ --top 10 --by pred_value --out report.md` writes funnel, shortlist, drop reasons, the whole ledger and the caveats.

## Checks and limits
- The tool tracks and gates; it computes nothing about materials. Every number in the table comes from another skill's script, and the ledger names the file.
- Gates are only as good as the rules; say in the report which rules are necessary conditions (alloy phase rules) and which are just filters.
- Column names are the contract between skills (`density_g_cm3`, `vec`, `delta_pct`, `energy_per_atom_eV`, `e_ads_eV`, `lcd_A`, `regime`, `width_um`, `pred_value`); rename on the way in rather than editing the table by hand.

## Output
`project.json`, `candidates.csv`, `ledger.jsonl` in the project directory, and a Markdown report.
