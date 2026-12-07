# Tutorial: Phase stability (formation energy and the convex hull)

**Skill:** [`phase-stability`](https://github.com/BaratiLab/materials-skills/tree/main/skills/phase-stability) · **Paper:** none. This is a workflow skill: the thermodynamic check that sits between the lab's crystal generators and property predictors ([Materials Knowledge Navigation Agent](https://arxiv.org/abs/2602.11123), [MatInformer](https://arxiv.org/abs/2308.16259)) and any claim that a generated compound could be made.

A generated or predicted compound is only a candidate until it is stable against the other phases of its chemical system. The skill does the bookkeeping: you bring the energies, it returns formation energy, energy above the convex hull and the mixture a compound would decompose into. It never looks energies up, because energies from different calculators cannot be mixed.

This tutorial has two parts. Part A is **real**: the Cu-Au system with every energy computed here, with the same EMT calculator (recorded in `docs/results/stability/`). Part B uses **synthetic** energies (`toy_phases.csv`: made-up numbers on a Cu-Zn and a Li-Fe-O system, chosen so that every answer can be checked on paper); they are not Cu-Zn or Li-Fe-O energies.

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
cp -r ../../docs/tutorials/data/phase-stability/. .    # the toy table for part B
```
Inputs: `toy_phases.csv` is in [`docs/tutorials/data/phase-stability/`](data/phase-stability/); the Cu-Au table of part A is [`docs/results/stability/cu_au_phases.csv`](../results/stability/cu_au_phases.csv). The script uses only the Python standard library.

## Part A. A real hull: Cu-Au with EMT
The table has one row per phase: `formula, energy_per_atom_eV`. Cu and Au are relaxed fcc metals, CuAu is the B2 (CsCl-type) structure. All three were relaxed with ASE's EMT by `experiments/10_stability_and_selection.sh` (the script builds each structure with `crystal-structure-tools` and relaxes it with `mlip-relaxation`).

```bash
cp ../../docs/results/stability/cu_au_phases.csv . && cat cu_au_phases.csv
```
```
formula,energy_per_atom_eV
Cu,-0.007036
Au,-0.000133
CuAu,-0.005437
```

### 1. Formation energies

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
  }
 ]
}
```

The elements get zero by definition (the lowest-energy row of each element is its reference). B2 CuAu forms with -0.0019 eV/atom under EMT: slightly favourable. This is the number `catalyst-screening` reads as `formation_energy_eV_atom`.

### 2. The hull

```bash
python scripts/stability.py hull cu_au_phases.csv --candidates CuAu --tol 0.05 --out hull.csv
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
  "CuAu"
 ],
 "n_phases": 3,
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
  }
 ],
 "caveat": "the hull is only as complete as phases.csv; a missing competing phase makes candidates look more stable"
}
```

B2 CuAu sits **on** the hull (`e_above_hull_eV` 0.0): the only competing mixture is pure Cu plus pure Au, and CuAu is below that line. Read the result with its limits:
- Only three phases competed. The real Cu-Au system has ordered L1_0 CuAu and L1_2 Cu3Au and AuCu3 phases; leaving them out can only make a candidate look *more* stable, never less.
- A formation energy of -2 meV/atom is far smaller than EMT's error. It is a screen, not a verdict; the tolerance of 0.05 eV/atom that the command uses is the usual size of a universal potential's error.
- `hull.csv` carries the same columns for use in the pipeline (step 4).

## Part B. A hull with unstable candidates (synthetic energies)
`toy_phases.csv` has two chemical systems in one table: Cu-Zn (five phases) and Li-Fe-O (five phases). Elements are at 0 eV/atom, so formation energy equals the listed energy. A candidate is compared only with phases made of its own elements, so the two systems do not interfere.

```bash
cat toy_phases.csv
```
```
formula,energy_per_atom_eV
Cu,0.0
Zn,0.0
CuZn,-0.5
Cu3Zn,-0.1
CuZn3,0.1
Li,0.0
Fe,0.0
O,0.0
LiFe,-1.0
LiFeO,-0.5
```

```bash
python scripts/stability.py hull toy_phases.csv --candidates Cu3Zn,CuZn3,LiFeO --tol 0.05 --out toy_hull.csv
```
```
{
 "tolerance_eV_atom": 0.05,
 "elements": [
  "Cu",
  "Fe",
  "Li",
  "O",
  "Zn"
 ],
 "phases_used": [
  "Cu",
  "Zn",
  "CuZn",
  "Cu3Zn",
  "CuZn3",
  "Li",
  "Fe",
  "O",
  "LiFe",
  "LiFeO"
 ],
 "n_phases": 10,
 "stable_within_tol": [],
 "results": [
  {
   "formula": "Cu3Zn",
   "formation_energy_eV_atom": -0.1,
   "e_above_hull_eV": 0.15,
   "on_hull": false,
   "stable_within_tol": false,
   "decomposes_to": "Cux0.5 + CuZnx0.5"
  },
  {
   "formula": "CuZn3",
   "formation_energy_eV_atom": 0.1,
   "e_above_hull_eV": 0.35,
   "on_hull": false,
   "stable_within_tol": false,
   "decomposes_to": "Znx0.5 + CuZnx0.5"
  },
  {
   "formula": "LiFeO",
   "formation_energy_eV_atom": -0.5,
   "e_above_hull_eV": 0.166667,
   "on_hull": false,
   "stable_within_tol": false,
   "decomposes_to": "Ox0.333333 + LiFex0.666667"
  }
 ],
 "caveat": "the hull is only as complete as phases.csv; a missing competing phase makes candidates look more stable"
}
```

You can check each line on paper:
- **Cu3Zn** (25% Zn) sits between Cu (0 eV) and CuZn (-0.5 eV at 50% Zn). The tie line at 25% Zn is -0.25 eV, the candidate is at -0.10 eV, so it is **0.15 eV/atom above the hull** and decomposes into half Cu and half CuZn.
- **CuZn3** (75% Zn) lies between CuZn (-0.5) and Zn (0): hull at -0.25, candidate at +0.10, so 0.35 above, decomposing into CuZn and Zn.
- **LiFeO** is a ternary. It has a *negative* formation energy (-0.5 eV/atom) and is still unstable: a mixture of two thirds LiFe (-1.0) and one third O (0) lies at -0.667, so LiFeO is 0.167 above it. A negative formation energy is not stability.

`stable_within_tol` is empty because all three are above the 0.05 tolerance. The search is exact: every mixture of at most as many phases as the candidate has elements is tried, with up to four elements and sixty competing phases per candidate.

## Part C. Gate the pipeline on it
Bring `e_above_hull_eV` back to a project and drop everything above the tolerance, keeping the reason. The three toy candidates stand in for a candidate list (the [`materials-pipeline` tutorial](materials-pipeline.md) explains the project):

```bash
python ../materials-pipeline/scripts/pipeline.py init proj --name 'toy hull' --target 'stable within 0.05 eV/atom' --modality crystal
python ../materials-pipeline/scripts/pipeline.py add proj --file cands.csv --col formula --source 'toy_phases.csv'
```
```
{"name": "toy hull", "target": "stable within 0.05 eV/atom", "modality": "crystal", "stage": "scope", "created": "2026-12-07"}
{"added": 3, "duplicates_skipped": 0, "empty_skipped": 0, "total": 3}
```

```bash
python ../materials-pipeline/scripts/pipeline.py record proj --stage stability --file toy_hull.csv --key formula --cols e_above_hull_eV && python ../materials-pipeline/scripts/pipeline.py gate proj --stage stability --rule 'e_above_hull_eV<=0.05'
```
```
{"matched": 3, "unmatched": 0, "columns": ["e_above_hull_eV"]}
{"kept": 0, "dropped": 3}
```

```bash
python ../materials-pipeline/scripts/pipeline.py status proj
```
```
{
 "project": "toy hull",
 "target": "stable within 0.05 eV/atom",
 "modality": "crystal",
 "stage": "scope",
 "candidates": 3,
 "active": 0,
 "dropped_by_stage": {
  "stability": 3
 },
 "missing_for_advance": {},
 "this_stage": {
  "skills": [
   "materials-literature-rag",
   "materials-data"
  ],
  "task": "State the property, the target value and the chemical space. Pull the known compounds and benchmark data."
 },
 "next_stage": {
  "stage": "generate",
  "skills": [
   "crystal-structure-tools",
   "alloy-design"
  ],
  "task": "Enumerate prototypes and substitutions, or import structures from your generator or a database."
 }
}
```

All three were above the tolerance, so all three were dropped, and the ledger stores each reason. A common tolerance is 0.025 to 0.1 eV/atom; say which one you used.

## What this does not tell you
The hull is only as complete as the table, energies must come from one calculator and one set of settings, entropy, temperature, surfaces and kinetics are ignored, and stability against decomposition is not synthesizability. Report it as one filter, not as proof.
