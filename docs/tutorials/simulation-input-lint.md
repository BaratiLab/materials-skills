# Tutorial: Simulation input lint (catch the input mistake before the job runs)

**Skill:** [`simulation-input-lint`](https://github.com/BaratiLab/materials-skills/tree/main/skills/simulation-input-lint) · **Paper:** none. This is a workflow skill: it packages the review an experienced user does before submitting a job, so the lab's DFT and MD agents (for example the [Catalyst-Agent](https://arxiv.org/abs/2603.01311) workflow) do not lose runs to avoidable input errors.

Most failed atomistic jobs fail on the input, not on the physics. This tutorial lints a VASP relaxation and a LAMMPS script that each contain deliberate mistakes, fixes them, and runs a cutoff-convergence test. The input files are **synthetic**: small hand-written files made to trigger the checks, not taken from a real project. The convergence energies are made up, with a plateau placed at 450 eV.

## Use cases
- **Before submitting:** errors (the job will fail or cannot do the task) and warnings (look at this) for INCAR, POSCAR, KPOINTS and LAMMPS inputs
- **Convergence tests:** the first cutoff or k-point setting after which the energy stays within a tolerance
- **A pipeline gate:** exit code 1 on any error, so an agent cannot submit a broken input

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill simulation-input-lint
cd skills/simulation-input-lint
cp -r ../../docs/tutorials/data/simulation-input-lint/. .    # the tutorial's input files
```
Inputs used below (`INCAR`, `POSCAR`, `KPOINTS`, `in.lammps`, `convergence.csv`) are in [`docs/tutorials/data/simulation-input-lint/`](data/simulation-input-lint/). The linter uses only the Python standard library.

## 1. Lint a VASP relaxation
`INCAR` is meant to relax silicon, but it was written in a hurry. Tell the linter the task and the POTCAR's `ENMAX` (400 eV here, read from your own POTCAR):

```bash
python scripts/lint.py incar INCAR --task relax --enmax 400
```
```
{
 "ok": false,
 "errors": [
  "ENCUT 300 is below ENMAX 400 of the POTCAR",
  "task is relax but NSW = 0: no ionic steps will be taken"
 ],
 "warnings": [
  "ISMEAR = 0 with SIGMA 0.3: Gaussian smearing wants SIGMA <= 0.05-0.1 eV for semiconductors and insulators",
  "ISPIN = 2 without MAGMOM: every atom starts at 1 muB; set initial moments explicitly (and check the result is not stuck in a metastable state)"
 ],
 "notes": [],
 "tags": 10
}
```

The exit code is 1 because there are two **errors**: `ENCUT` is below the POTCAR's `ENMAX`, and `NSW = 0` means a "relaxation" that takes no ionic steps. The two **warnings** are prompts to look: Gaussian smearing with `SIGMA = 0.3`, and `ISPIN = 2` with no `MAGMOM`. Fix the file and lint again:

```bash
sed -i.bak -e 's/ENCUT = 300/ENCUT = 520/' -e 's/NSW = 0/NSW = 80/' -e 's/SIGMA = 0.3/SIGMA = 0.05/' -e 's/EDIFF = 1E-3/EDIFF = 1E-6/' -e '/ISPIN/d' INCAR && echo 'EDIFFG = -0.01' >> INCAR && cat INCAR
```
```
SYSTEM = Si relax
ENCUT = 520
PREC = Accurate
EDIFF = 1E-6
IBRION = 2
ISIF = 3
NSW = 80
ISMEAR = 0
SIGMA = 0.05
EDIFFG = -0.01
```

```bash
python scripts/lint.py incar INCAR --task relax --enmax 400
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [],
 "notes": [],
 "tags": 10
}
```

No errors or warnings. The linter does not know your pseudopotential choice, functional or magnetic ordering; the skill says so, and your report should too.

## 2. Check the structure and the k-point grid

```bash
python scripts/lint.py poscar POSCAR
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [],
 "notes": [],
 "atoms": 2,
 "volume_A3": 40.048,
 "volume_per_atom_A3": 20.024,
 "shortest_distance_A": 2.352
}
```

The POSCAR is the silicon primitive cell: volume 40.05 A^3 for two atoms, nearest-neighbour distance 2.352 A. The linter computes both from the lattice, so a wrong scale factor or an overlap shows up here. Now the k-points:

```bash
python scripts/lint.py kpoints KPOINTS --poscar POSCAR
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [
  "k-point spacing 1.00 1/A exceeds 0.4 for a semiconductor or insulator; test convergence with a denser grid"
 ],
 "notes": [],
 "grid": [
  2,
  2,
  2
 ],
 "spacing_1_per_A": [
  1.002,
  1.002,
  1.002
 ],
 "total_kpoints": 8,
 "reciprocal_lengths": [
  2.004,
  2.004,
  2.004
 ]
}
```

A 2x2x2 grid gives a spacing of 1.00 per angstrom, well above the 0.4 the linter allows for a semiconductor. Use `--metal` for metals, where it asks for a denser grid. Make the grid 8x8x8 and check again:

```bash
sed -i.bak 's/2 2 2/8 8 8/' KPOINTS && python scripts/lint.py kpoints KPOINTS --poscar POSCAR
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [],
 "notes": [],
 "grid": [
  8,
  8,
  8
 ],
 "spacing_1_per_A": [
  0.25,
  0.25,
  0.25
... (8 more lines)
```

## 3. Lint a LAMMPS script
`in.lammps` has the right ingredients in the wrong order.

```bash
python scripts/lint.py lammps in.lammps
```
```
{
 "ok": false,
 "errors": [
  "pair_coeff before pair_style",
  "fix nvt and fix npt are both defined: two thermostats on the same atoms (unfix one before the next run)"
 ],
 "warnings": [
  "timestep 0.008 ps is large for metal units (typically 0.001-0.002 ps; 0.0005 with hydrogen)",
  "no minimize before dynamics: a bad starting structure can blow up the first steps"
 ],
 "notes": [],
 "units": "metal",
 "timestep": 0.008,
 "steps": 10000,
 "commands": 12
}
```

Two errors: `pair_coeff` comes before `pair_style`, and an `nvt` and an `npt` fix are both defined, which puts two thermostats on the same atoms. The two warnings: a timestep of 0.008 ps (8 fs) is large for `metal` units, and there is no `minimize` before dynamics. The linter does not expand included files, variables or loops. Reorder the commands, drop the second ensemble and add a minimization:

```bash
# put pair_style before pair_coeff, remove the npt fix, add a minimize, set timestep 0.002
python scripts/lint.py lammps in.lammps
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [],
 "notes": [],
 "units": "metal",
 "timestep": 0.002,
 "steps": 10000,
 "commands": 12
}
```

## 4. Convergence, not just settings
A clean input can still be unconverged. `convergence.csv` is a cutoff series (energy per atom against `ENCUT`):

```bash
cat convergence.csv
```
```
encut,energy_per_atom
200,-5.2110
250,-5.3562
300,-5.4021
350,-5.4187
400,-5.4231
450,-5.4243
500,-5.4247
550,-5.4248
600,-5.4248
```

```bash
python scripts/lint.py convergence convergence.csv --x encut --y energy_per_atom --tol 0.001
```
```
{
 "ok": true,
 "errors": [],
 "warnings": [],
 "notes": [
  "reference = value at largest encut (-5.4248)"
 ],
 "converged_at": 450.0,
 "tolerance": 0.001,
 "last_step_change": 0.0,
 "points": 9
}
```

The first cutoff after which every value is within 1 meV of the largest is **450 eV**, so 450 eV is the cheapest converged setting, and the 520 eV in the fixed INCAR is above it. If the last two points still differed by more than the tolerance, the command would exit with an error instead of naming a value. Energy convergence does not guarantee that forces or energy differences are converged: test the quantity you will report.

## 5. Where this sits in a project
`simulation-input-lint` is the bottom rung of the trust ladder (inputs) and the `inputs` stage of the `simulator` flow. Once the settings are frozen, record them on the project with `pipeline.py record-all` so every candidate shares them and the ledger says where they came from. The [`materials-pipeline` tutorial](materials-pipeline.md) shows the ledger.
