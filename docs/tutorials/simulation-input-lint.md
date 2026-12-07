---
title: "simulation-input-lint"
parent: "Trust: checking the simulator"
grand_parent: Tutorials
nav_order: 1
---

# Tutorial: Simulation input lint (catch the input mistake before the job runs)

**Skill:** [`simulation-input-lint`](https://github.com/BaratiLab/materials-skills/tree/main/skills/simulation-input-lint) · **Paper:** none. This is a workflow skill: it packages the review an experienced user does before submitting a job, so the lab's DFT and MD agents (for example the [Catalyst-Agent](https://arxiv.org/abs/2603.01311) workflow) do not lose runs to avoidable input errors.

Most failed atomistic jobs fail on the input, not on the physics. This tutorial lints **real, public input files**: an INCAR (a hybrid-functional relaxation), a POSCAR and a KPOINTS file from the [pymatgen](https://github.com/materialsproject/pymatgen) test files (they are not necessarily from one calculation) and two example scripts from the [LAMMPS](https://github.com/lammps/lammps) distribution. They are downloaded when you run the commands and linted exactly as published; the findings are whatever the linter reports for them. A convergence series then comes from a real LAMMPS run. The tutorial ships no input files.

## Use cases
- **Before submitting:** errors (the job will fail or cannot do the task) and warnings (look at this) for INCAR, POSCAR, KPOINTS and LAMMPS inputs
- **Convergence tests:** the first cutoff or k-point setting after which the energy stays within a tolerance
- **A pipeline gate:** exit code 1 on any error, so an agent cannot submit a broken input

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill simulation-input-lint
cd skills/simulation-input-lint
for f in INCAR POSCAR KPOINTS; do curl -sLO https://raw.githubusercontent.com/materialsproject/pymatgen/master/test-files/io/vasp/inputs/$f; done
curl -sLO https://raw.githubusercontent.com/lammps/lammps/develop/examples/melt/in.melt; curl -sLO https://raw.githubusercontent.com/lammps/lammps/develop/examples/KAPPA/in.heatflux
```
The linter uses only the Python standard library.

## 1. Lint a VASP INCAR
The file asks for a structure relaxation (`NSW=99`, `ISIF=3`) with a hybrid functional. The linter checks tags against the task; `--enmax` takes the POTCAR's `ENMAX` if you want the cutoff checked against it:

```bash
python scripts/lint.py incar INCAR --task relax
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [
  "EDIFFG not set: default 10 x EDIFF energy criterion; set a force criterion such as -0.02",
  "EDIFF 0.0001 is loose for relaxations; use 1e-5 or tighter so forces are meaningful"
 ],
 "notes": [],
 "tags": 28
}
```

Exit code 0: nothing will make the job fail, and the two warnings are fair for a relaxation: no force criterion (`EDIFFG`) is set, and `EDIFF = 1E-4` is looser than the 1E-5 the linter wants for meaningful forces. The linter does not know the pseudopotential, the functional's cost, or whether `ISPIN = 2` has sensible starting moments; the skill says so, and a report should too. To see an error, check the same file against a POTCAR whose `ENMAX` is higher than the `ENCUT` it sets:

```bash
python scripts/lint.py incar INCAR --task relax --enmax 600      # pretend the POTCAR's ENMAX is 600 eV
```
```
{
 "ok": false,
 "errors": [
  "ENCUT 500 is below ENMAX 600 of the POTCAR"
 ],
 "warnings": [
  "EDIFFG not set: default 10 x EDIFF energy criterion; set a force criterion such as -0.02",
  "EDIFF 0.0001 is loose for relaxations; use 1e-5 or tighter so forces are meaningful"
 ],
 "notes": [],
 "tags": 28
}
exit code 1
```

## 2. Check the structure and the k-point grid

```bash
python scripts/lint.py poscar POSCAR
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [
  "no species line (VASP 4 format): the POTCAR order is the only record of the elements"
 ],
 "notes": [],
 "atoms": 24,
 "volume_A3": 300.657,
 "volume_per_atom_A3": 12.527,
 "shortest_distance_A": 1.538
}
```

The POSCAR is a 24-atom cell (4 Fe, 4 P, 16 O) with a volume of 300.7 A^3 and a shortest distance of 1.54 A, which is a P-O bond and is plausible. It is in the VASP 4 format, which lists no element symbols, so the linter warns that the POTCAR order is the only record of the species. Now the k-points:

```bash
python scripts/lint.py kpoints KPOINTS --poscar POSCAR
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [],
 "notes": [],
 "grid": [
  2,
  4,
  6
 ],
 "spacing_1_per_A": [
  0.302,
  0.259,
  0.22
 ],
 "total_kpoints": 48,
 "reciprocal_lengths": [
  0.603,
  1.036,
  1.32
 ]
}
```

A 2x4x6 grid gives spacings of 0.22 to 0.30 per angstrom, inside the 0.4 the linter allows for a semiconductor (use `--metal` for metals).

## 3. Lint LAMMPS scripts
The LAMMPS `melt` example (a Lennard-Jones liquid) and the `KAPPA/in.heatflux` example (a heat-flux calculation):

```bash
python scripts/lint.py lammps in.melt
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [
  "no timestep: LAMMPS default for units lj is used",
  "no minimize before dynamics: a bad starting structure can blow up the first steps"
 ],
 "notes": [],
 "units": "lj",
 "timestep": null,
 "steps": 250,
 "commands": 15
}
```

```bash
python scripts/lint.py lammps in.heatflux      # key fields
```
```
True ['no timestep: LAMMPS default for units lj is used', 'no minimize before dynamics: a bad starting structure can blow up the first steps'] lj 52
```

Both scripts are valid and both draw the same two warnings, which are fair for examples: `lj` units with no explicit timestep fall back to the LAMMPS default, and neither minimizes before dynamics. The linter does not expand included files, variables or loops (`in.heatflux` has many of them), so a clean report is not a guarantee. To see an error, remove the `pair_style` line from the melt example and lint again:

```bash
grep -v '^pair_style' in.melt > in.broken
python scripts/lint.py lammps in.broken
```
```
{
 "ok": false,
 "errors": [
  "pair_coeff before pair_style",
  "no pair_style: atoms do not interact"
 ],
 "warnings": [
  "no timestep: LAMMPS default for units lj is used",
  "no minimize before dynamics: a bad starting structure can blow up the first steps"
 ],
 "notes": [],
 "units": "lj",
 "timestep": null,
 "steps": 250,
 "commands": 14
}
exit code 1
```

## 4. Convergence, not just settings
A clean input can still be unconverged. The example series is the static energy per atom of solid argon (864 atoms, Lennard-Jones, 5.30 A lattice) in LAMMPS for pair cutoffs from 4 to 12 A, recorded in [`docs/results/lint/convergence.csv`](../results/lint/convergence.csv) (written by `python experiments/lammps_runs.py cutoff`). Any CSV with one column for the setting and one for the energy works:

```bash
cat ../../docs/results/lint/convergence.csv
```
```
cutoff_A,energy_per_atom_eV
4,-0.060834
5,-0.060834
6,-0.068914
7,-0.078999
8,-0.081153
9,-0.083368
10,-0.085415
11,-0.085551
12,-0.086400
```

```bash
python scripts/lint.py convergence ../../docs/results/lint/convergence.csv --x cutoff_A --y energy_per_atom_eV --tol 0.001
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [],
 "notes": [
  "reference = value at largest cutoff_A (-0.0864)"
 ],
 "converged_at": 10.0,
 "tolerance": 0.001,
 "last_step_change": 0.000849,
 "points": 9
}
```

The first cutoff after which every value is within 1 meV of the value at 12 A is **10 A**. The energy keeps changing slowly with cutoff because a truncated Lennard-Jones tail still contributes: at 9 A the energy is still 3 meV off. If the last two points still differed by more than the tolerance, the command would exit with an error instead of naming a value. Energy convergence does not guarantee that forces or energy differences are converged: test the quantity you will report. The same command applies to `ENCUT` and k-point series from a DFT code.

## 5. Where this sits in a project
`simulation-input-lint` is the bottom rung of the trust ladder (inputs) and the `inputs` stage of the `simulator` flow. Once the settings are frozen, record them on the project with `pipeline.py record-all` so every candidate shares them and the ledger says where they came from. The [`materials-pipeline` tutorial](materials-pipeline.md) shows the ledger.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** your own INCAR, POSCAR, KPOINTS, LAMMPS script or convergence series (`convergence series.csv --x <column> --y <column>`).
- **Names that are fixed:** none; pass `--enmax` from your POTCAR and `--task` for the job type.
- **In the pipeline:** In a project, this skill fills the **relax** stage of the `crystal` flow (columns `energy_per_atom_eV`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
