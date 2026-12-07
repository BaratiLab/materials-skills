---
title: "polymer-md"
parent: "Discover: polymers and CO2 solvents"
grand_parent: Tutorials
nav_order: 3
---

# Tutorial: PolyJarvis (amorphous polymer MD: cell, convergence, Tg)

**Skill:** [`polymer-md`](https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-md) · **Source:**
- Alexander Zhao, Achuth Chandrasekhar, Amir Barati Farimani, *PolyJarvis: An LLM-Orchestrated Agent for Automated All-Atom Molecular Dynamics of Amorphous Homopolymers*, arXiv 2026, [arXiv:2604.02537](https://arxiv.org/abs/2604.02537)

PolyJarvis plans a polymer MD campaign with an agent and executes it with deterministic stages: EMC builds the cell, LAMMPS equilibrates it behind a convergence gate and computes density, Tg and bulk modulus. This tutorial runs the same bookkeeping on a **recorded LAMMPS simulation that is small enough to run in minutes**: a Kremer-Grest bead-spring melt (30 chains of 50 beads, FENE bonds, Lennard-Jones beads, reduced units, P* = 0.5). It is a coarse-grained model of a generic polymer, not an all-atom model of any real one, so the temperatures are in reduced units and are not comparable with experiment.

The simulation was run three times with different random seeds and its two output tables, a density series and a cooling scan, are committed in [`docs/results/polymer/`](../results/polymer/) (seed 1 is used below, the other two are summarised in step 4). The skill reads those tables; it does not care which program wrote them. [`experiments/14_polymer_kg.sh`](../../experiments/14_polymer_kg.sh) is the example producer and takes about 10 minutes if you want to regenerate them, but nothing in the tutorial needs it.

## Use cases
- **Cell size:** the box edge for a target density and a loose build density (all-atom sizing arithmetic)
- **Equilibration gate:** drift and block error of a density series
- **Glass transition:** a hinge fit of density against temperature, with the fit compared against a single line

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill polymer-md
cd skills/polymer-md
```
The skill uses only the Python standard library. The inputs are `docs/results/polymer/thermo_seed1.csv` and `cooling_seed1.csv`.

## 1. Size an all-atom cell
Arithmetic for the PolyJarvis workflow: 10 chains of 40 polystyrene repeat units (104.15 g/mol each) at a target density of 1.05 g/cm3, built loosely at 0.3 g/cm3 and compressed afterwards. (This step does not use the simulation below.)

```bash
python scripts/polymd.py box --unit-mass 104.15 --units 40 --chains 10 --density 1.05 --build-density 0.3      # key fields
```
```
{
 "total_mass_g_mol": 41660.0,
 "volume_A3": 65883.9,
 "edge_A": 40.389,
 "build_edge_A": 61.322,
 "check": "edge must exceed twice the cutoff (2 x 12 A = 24 A is typical); chains should not span the box (end-to-end distance < edge)",
 "edge_ok_for_12A_cutoff": true
}
```

## 2. Gate equilibration
After the soft push-off, `thermo_seed1.csv` holds the number density every 0.5 tau during the first 200 tau of NPT at T* = 1.0. The gate looks at the last half of the series:

```bash
python scripts/polymd.py converge thermo_seed1.csv --col density      # key fields
```
```
{
 "n_window": 200,
 "mean": 0.914171,
 "drift_rel": 0.004336,
 "block_means": [
  0.913527,
  0.91251,
  0.913656,
  0.915322,
  0.91584
 ],
 "block_se": 0.000614,
 "converged": true,
 "fails": []
}
```

In seed 1 the last 100 tau drift by 0.43% of the mean and the standard error is 0.06%, so the gate passes, but close to its 0.5% tolerance. Seeds 2 and 3 drift by 0.06% and 0.15% (`converge_seed2.json`, `converge_seed3.json`). The series starts at 0.86 and rises to about 0.91 early on; the gate looks only at the second half, so that start-up transient does not count against it.

## 3. Glass transition from a cooling scan
The melt is cooled in steps of 0.025 from T* = 1.2 to 0.15 (43 temperatures, 150 tau each, density averaged over the second half of each stage):

```bash
head -4 cooling_seed1.csv
```
```
T,density
1.20,0.86914
1.18,0.87482
1.15,0.88012
```

```bash
python scripts/polymd.py tg cooling_seed1.csv --t T --y density      # key fields; 'K' means reduced units here
```
```
{
 "tg_K": 0.4,
 "tg_95ci_K": [
  0.4,
  0.4
 ],
 "expansion_glassy_per_K": 0.12450736,
 "expansion_rubbery_per_K": 0.22455779,
 "sse_hinge": 0.00010489261751715286,
 "sse_single_line": 0.0013999652222372128,
 "hinge_improves_fit": true,
 "slope_ratio_rubbery_over_glassy": 1.804
}
```

The hinge puts the glass transition at **T\* = 0.40**, and the two-line fit has about 13 times less squared error than a single line (1.0e-4 against 1.4e-3); the rubbery slope is 1.8 times the glassy one. The reported 95% interval is degenerate (0.40 to 0.40) because the hinge sits on a grid temperature in every bootstrap resample: with 0.025 steps the resolution of Tg is about 0.025. All three seeds give 0.40 (`tg_summary.json`: mean 0.40, standard deviation 0.0), which means the seed-to-seed spread is below the grid resolution, not that it is zero. This is a fast scan (150 tau per temperature), and the skill's note applies: simulated Tg depends on the cooling rate.

## 4. What the other commands do
With an all-atom NPT run, `modulus` gives the bulk modulus from volume fluctuations (or a pressure-volume scan), and `grade` compares density and Tg with handbook values within stated tolerances:
```bash
python scripts/polymd.py modulus npt.csv --volume vol --temp 300
python scripts/polymd.py grade --polymer aPS --density <md density> --tg <md Tg>
```
They are not run here because the simulation above is coarse-grained: grading a reduced-unit Tg against atactic polystyrene's 373 K would compare unlike quantities. `python scripts/polymd.py references` prints the handbook table and its sources.

## What this does not tell you
A passed gate means the density stopped drifting, not that the chains are equilibrated: check the end-to-end distance and relaxation time too. A small bead-spring melt has finite-size noise; the three seeds here agree on the grid. Real polymers need an all-atom force field and a build and equilibration protocol that takes days, not minutes.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a density series from your own run (`converge thermo.csv --col <column>`) and a cooling scan (`tg cooling.csv --t <temperature column> --y <density column>`); for `modulus`, volume and temperature or pressure columns.
- **Names that are fixed:** none: every column is named on the command line. Temperatures are in whatever units your run used; the glass-transition note about kelvin applies only to real units.
- **In the pipeline:** In a project, this skill fills the **simulate** stage of the `polymer` flow (columns `tg_K`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
