---
title: "phase-stability"
parent: "Discover: crystals, alloys and processing"
grand_parent: Tutorials
nav_order: 8
---

# Tutorial: Phase stability (formation energy and the convex hull)

**Skill:** [`phase-stability`](https://github.com/BaratiLab/materials-skills/tree/main/skills/phase-stability) · **Paper:** none. This is a workflow skill: the thermodynamic check that sits between the lab's crystal generators and property predictors ([Materials Knowledge Navigation Agent](https://arxiv.org/abs/2602.11123), [MatInformer](https://arxiv.org/abs/2308.16259)) and any claim that a generated compound could be made.

A generated or predicted compound is only a candidate until it is stable against the other phases of its chemical system. The skill does the bookkeeping: you bring the energies, it returns formation energy, energy above the convex hull and the mixture a compound would decompose into. It never looks energies up, because energies from different calculators cannot be mixed.

The inputs here are **computed by this repo's own tools**: `crystal-structure-tools` builds five Cu-Au structures from prototypes and `mlip-relaxation` relaxes each with ASE's EMT ([`experiments/10_stability_and_selection.sh`](../../experiments/10_stability_and_selection.sh) reproduces them in seconds). EMT is a cheap model potential, so the energies are not DFT, and the question answered is only "what does the hull say for these EMT energies".

## Use cases
- **Is it stable?** Energy above the hull for each candidate, against the phases you have
- **What does it become?** The mixture of phases an unstable candidate decomposes into
- **Catalyst screens:** the formation energy that `catalyst-screening` takes as `formation_energy_eV_atom`
- **A pipeline gate:** keep only candidates within a tolerance of the hull

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill phase-stability
cd skills/phase-stability
cp ../../docs/results/stability/cu_au_phases.csv .    # five relaxed Cu-Au phases, EMT energies
```
The script uses only the Python standard library.

## 1. The table
One row per phase: `formula, energy_per_atom_eV`. Cu and Au are relaxed fcc metals; CuAu is the B2 (CsCl-type) structure; CuAu2 and Cu2Au are the open fluorite-type prototype, which does not occur at those compositions.

```bash
cat cu_au_phases.csv
```
```
formula,energy_per_atom_eV
Cu,-0.007036
Au,-0.000133
CuAu,-0.005437
CuAu2,0.259839
Cu2Au,0.386258
```

## 2. Formation energies

```bash
python scripts/stability.py formation cu_au_phases.csv
```
```
{
 "calculator_note": "all energies must come from one calculator",
 "reference_energies_eV_atom": {
  "Au": -0.000133,
  "Cu": -0.007036
 },
 "phases": [
  {
   "formula": "Cu",
   "energy_per_atom_eV": -0.007036,
   "formation_energy_eV_atom": 0.0
  },
  {
   "formula": "Au",
   "energy_per_atom_eV": -0.000133,
   "formation_energy_eV_atom": 0.0
  },
  {
   "formula": "CuAu",
   "energy_per_atom_eV": -0.005437,
   "formation_energy_eV_atom": -0.001852
  },
  {
   "formula": "CuAu2",
   "energy_per_atom_eV": 0.259839,
   "formation_energy_eV_atom": 0.262273
  },
  {
   "formula": "Cu2Au",
   "energy_per_atom_eV": 0.386258,
   "formation_energy_eV_atom": 0.390993
  }
 ]
}
```

The elements get zero by definition (the lowest-energy row of each element is its reference). B2 CuAu forms with -0.0019 eV/atom: slightly favourable. CuAu2 and Cu2Au have large positive formation energies. This is the number `catalyst-screening` reads as `formation_energy_eV_atom`.

## 3. The hull

```bash
python scripts/stability.py hull cu_au_phases.csv --candidates CuAu,CuAu2,Cu2Au --tol 0.05 --out hull.csv
```
```
{
 "tolerance_eV_atom": 0.05,
 "elements": [
  "Au",
  "Cu"
 ],
 "phases_used": [
  "Cu",
  "Au",
  "CuAu",
  "CuAu2",
  "Cu2Au"
 ],
 "n_phases": 5,
 "stable_within_tol": [
  "CuAu"
 ],
 "results": [
  {
   "formula": "CuAu",
   "formation_energy_eV_atom": -0.001852,
   "e_above_hull_eV": 0.0,
   "on_hull": true,
   "stable_within_tol": true,
   "decomposes_to": ""
  },
  {
   "formula": "CuAu2",
   "formation_energy_eV_atom": 0.262273,
   "e_above_hull_eV": 0.263508,
   "on_hull": false,
   "stable_within_tol": false,
   "decomposes_to": "Aux0.333333 + CuAux0.666667"
  },
  {
   "formula": "Cu2Au",
   "formation_energy_eV_atom": 0.390993,
   "e_above_hull_eV": 0.392228,
   "on_hull": false,
   "stable_within_tol": false,
   "decomposes_to": "Cux0.333333 + CuAux0.666667"
  }
 ],
 "caveat": "the hull is only as complete as phases.csv; a missing competing phase makes candidates look more stable"
}
```

You can check the numbers on paper:
- **CuAu** sits **on** the hull (`e_above_hull_eV` 0.0): the only competing mixture is Cu plus Au, and CuAu is below that line.
- **CuAu2** (one third Cu) lies between Au (-0.000133 eV) and CuAu (-0.005437 eV at half Cu). The tie line at one third Cu is -0.0037 eV, the candidate is at +0.2598 eV, so it is **0.2635 eV/atom above the hull** and decomposes into one third Au and two thirds CuAu.
- **Cu2Au** is 0.392 eV/atom above the hull and decomposes into Cu and CuAu.

`stable_within_tol` lists only CuAu. The search is exact: every mixture of at most as many phases as the candidate has elements is tried, with up to four elements and sixty competing phases per candidate. `hull.csv` carries the same columns for the pipeline (step 4). Read the result with its limits:
- Only five phases competed. The real Cu-Au system has ordered L1_0 CuAu and L1_2 Cu3Au and AuCu3 phases, which are not among the prototypes; leaving them out can only make a candidate look *more* stable, never less.
- A formation energy of -2 meV/atom is far smaller than EMT's error. It is a screen, not a verdict; 0.05 eV/atom is the usual size of a universal potential's error.

## 4. Gate the pipeline on it
Bring `e_above_hull_eV` back to a project and drop everything above the tolerance, keeping the reason ([`materials-pipeline` tutorial](materials-pipeline.md)):

```bash
# cands.csv lists the three candidates, one formula per row
python ../materials-pipeline/scripts/pipeline.py init proj --name 'Cu-Au hull' --target 'within 0.05 eV/atom of the hull' --modality crystal
python ../materials-pipeline/scripts/pipeline.py add proj --file cands.csv --col formula --source 'cu_au_phases.csv'
python ../materials-pipeline/scripts/pipeline.py record proj --stage stability --file hull.csv --key formula --cols e_above_hull_eV
python ../materials-pipeline/scripts/pipeline.py gate proj --stage stability --rule 'e_above_hull_eV<=0.05'
```
```
{"name": "Cu-Au hull", "target": "within 0.05 eV/atom of the hull", "modality": "crystal", "stage": "scope", "created": "2026-12-07"}
{"added": 3, "duplicates_skipped": 0, "empty_skipped": 0, "total": 3}
{"matched": 3, "unmatched": 0, "columns": ["e_above_hull_eV"]}
{"kept": 1, "dropped": 2}
```

```bash
grep -h dropped proj/candidates.csv | cut -d, -f3,6,7
```
```
representation,dropped_at,drop_reason
CuAu2,stability,e_above_hull_eV=0.263508 fails e_above_hull_eV<=0.05
Cu2Au,stability,e_above_hull_eV=0.392228 fails e_above_hull_eV<=0.05
```

One candidate stays and two are dropped, and the ledger stores each reason. A common tolerance is 0.025 to 0.1 eV/atom; say which one you used.

## What this does not tell you
The hull is only as complete as the table, energies must come from one calculator and one set of settings, entropy, temperature, surfaces and kinetics are ignored, and stability against decomposition is not synthesizability. Report it as one filter, not as proof.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a CSV of phases and their energies from one calculator.
- **Names that are fixed:** `formula` and `energy_per_atom_eV`. Include the elemental reference phases (the lowest-energy row of each element is the reference); candidates must lie inside the elements you supply, with at most four elements.
- **In the pipeline:** In a project, this skill fills the **stability** stage of the `crystal` flow (columns `e_above_hull_eV`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
