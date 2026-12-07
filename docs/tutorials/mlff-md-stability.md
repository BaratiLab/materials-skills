---
title: "mlff-md-stability"
parent: "Trust: checking the simulator"
grand_parent: Tutorials
nav_order: 3
---

# Tutorial: Beyond Force Metrics (force fields judged by MD stability)

**Skill:** [`mlff-md-stability`](https://github.com/BaratiLab/materials-skills/tree/main/skills/mlff-md-stability) · **Sources:**
- Shagun Maheshwari, Zhengxian Tang, Janghoon Ock, Adeesh Kolluru, Amir Barati Farimani, John R. Kitchin, *Beyond Force Metrics: Pre-Training MLFFs for Stable MD Simulations*, arXiv 2025, [arXiv:2506.14850](https://arxiv.org/abs/2506.14850)
- Yuyang Wang, Changwen Xu, Zijie Li, Amir Barati Farimani, *Denoise Pretraining on Nonequilibrium Molecules for Accurate and Transferable Neural Potentials*, arXiv 2023, [arXiv:2303.02216](https://arxiv.org/abs/2303.02216)
- Zhang, Li, Barati Farimani, *Pretraining Strategy for Neural Potentials*, [arXiv:2402.15921](https://arxiv.org/abs/2402.15921)

Two force fields with the same force error can behave very differently in MD, so a force-field check should run the dynamics and analyse the trajectory. The skill reads trajectories and energy series from any MD code. The example inputs are recorded in [`docs/results/mlff/`](../results/mlff/): an 8 ps Langevin trajectory of a 256-atom fcc copper cell at 300 K, one at 2500 K, and a 300 K NVE energy series, all from ASE's EMT potential ([`experiments/15_emt_md.sh`](../../experiments/15_emt_md.sh)). EMT is a classical potential, not a machine-learned one, so these runs exercise the skill's measurements and say nothing about a machine-learned force field. The paper's trained models are not part of this repository.

## Use cases
- **Stability:** the first frame in which a bond present at the start has stretched by more than 0.5 A
- **Energy conservation:** drift and fluctuation of the NVE total energy
- **Structure:** how far the radial distribution function of one trajectory is from another
- **Smoothness:** how much the forces change for a small displacement

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill mlff-md-stability --skill crystal-structure-tools
pip install numpy ase
cd skills/mlff-md-stability
```

## 1. Inputs
Trajectories are `.npz` files with `positions` (frames, atoms, 3), `cell` and `symbols`, written every 80 fs (40 steps of 2 fs); the NVE energy series is a CSV with time and total energy.

## 2. Stability
Bonds are the pairs closer than 1.2 times the sum of covalent radii in the first frame; the 0.5 A threshold is the one used in MD stability studies. Frames are 80 fs apart (40 steps of 2 fs):

```bash
python scripts/mlffmd.py stability ../../docs/results/mlff/t300.npz --dt-fs 80      # key fields
```
```
{'frames': 102, 'bonds': 1536, 'max_deviation_A': 0.4294, 'stable': True, 'collapse_time_ps': None, 'simulated_time_ps': 8.08}
```

```bash
python scripts/mlffmd.py stability ../../docs/results/mlff/t2500.npz --dt-fs 80      # key fields
```
```
{'frames': 102, 'bonds': 1536, 'max_deviation_A': 4.1366, 'stable': False, 'collapse_frame': 2, 'collapse_time_ps': 0.16}
```

At 300 K no bond moves by more than the threshold; the largest excursion over 1,536 bonds and 8 ps (0.43 A) is not far below it, which is why the threshold should be set from a reference trajectory at the same temperature. At 2500 K the check fires in the third frame (0.16 ps): thermal motion alone moves a bond by more than 0.5 A. That is physics, not a force-field failure, but it is the signal the skill is built to catch: a model whose MD tears a structure apart at a temperature where the reference does not.

## 3. Energy conservation
An NVE run after a 1 ps thermalisation; the total energy should stay flat:

```bash
python scripts/mlffmd.py drift nve.csv --time t_ps --energy etot_eV --atoms 256
```
```
{
 "drift_meV_atom_ps": -0.0,
 "fluctuation_meV_atom": 0.0019,
 "span_ps": 8.0,
 "note": "NVE only; a drift of order 1 meV/atom/ps or more signals non-conservative forces or too large a time step"
}
```

The drift is indistinguishable from zero and the fluctuation is 0.002 meV per atom, far below the roughly 1 meV/atom/ps at which the skill's note suspects non-conservative forces or too long a time step. EMT's forces are exact derivatives of its energy, so this is the expected result for a conservative potential.

## 4. Structure
`rdf` compares the radial distribution functions of two trajectories. Here they are the 300 K and 2500 K runs, so the mean absolute difference (0.66) is large; the tallest bin falls in the same place in both (2.58 A). For a force-field check the second trajectory would be the reference method at the same temperature and density:

```bash
python scripts/mlffmd.py rdf t300.npz t2500.npz --rmax 6
```
```
{
 "rmax_A": 6.0,
 "bins": 120,
 "rdf_mae": 0.65869,
 "first_peak_A": [
  2.575,
  2.575
 ],
 "periodic": true,
 "note": "compare against a reference trajectory from the training method (DFT/AIMD) at the same T and density"
}
```

## 5. Smoothness
The size of the force change for small random displacements of a structure, in eV/A per A, and its spread. Rough force fields show large values and spread:

```bash
python scripts/mlffmd.py smoothness Cu.cif --calc emt
```
```
{
 "calculator": "emt",
 "delta_A_rms": 0.01,
 "samples": 20,
 "dF_dx_mean_eV_A2": 10.0792,
 "dF_dx_cv": 0.1994,
 "note": "compare two force fields on the same structures: a larger or more variable |dF|/|dx| at fixed accuracy means rougher forces (Beyond Force Metrics)"
}
```

## What this does not tell you
It cannot tell you whether a *machine-learned* force field is good: that needs that model's trajectories and a reference to compare with (`errors` reads prediction arrays with keys `E_true E_pred F_true F_pred` from the model you test; no such file is included here). A stable run is not an accurate one, and a drift near zero says only that forces are conservative.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a trajectory ASE reads (extxyz, LAMMPS dump, traj) or an `.npz` file, an NVE energy CSV (`drift nve.csv --time <column> --energy <column> --atoms <n>`), and for `errors` an `.npz` of predictions.
- **Names that are fixed:** `positions` (frames, atoms, 3) and optionally `cell` and `symbols` in a trajectory `.npz`; `E_true`, `E_pred`, `F_true` and `F_pred` in a predictions `.npz`.
- **In the pipeline:** In a project, this skill fills the **simulate** stage of the `polymer` flow (columns `tg_K`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
