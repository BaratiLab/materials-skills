# Tutorial: Beyond Force Metrics (force fields judged by MD stability)

**Skill:** [`mlff-md-stability`](https://github.com/BaratiLab/materials-skills/tree/main/skills/mlff-md-stability) · **Sources:**
- Shagun Maheshwari, Zhengxian Tang, Janghoon Ock, Adeesh Kolluru, Amir Barati Farimani, John R. Kitchin, *Beyond Force Metrics: Pre-Training MLFFs for Stable MD Simulations*, arXiv 2025, [arXiv:2506.14850](https://arxiv.org/abs/2506.14850)
- Yuyang Wang, Changwen Xu, Zijie Li, Amir Barati Farimani, *Denoise Pretraining on Nonequilibrium Molecules for Accurate and Transferable Neural Potentials*, arXiv 2023, [arXiv:2303.02216](https://arxiv.org/abs/2303.02216)
- Zehua Zhang, Zijie Li, Amir Barati Farimani, *Pretraining Strategy for Neural Potentials*, arXiv 2024, [arXiv:2402.15921](https://arxiv.org/abs/2402.15921)

Two force fields with the same force error can behave very differently in MD. This tutorial uses **synthetic** trajectories of a water molecule: one stays intact, the other stretches a bond after 250 frames, the pattern the paper saw between pretrained and from-scratch models.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill mlff-md-stability
pip install numpy ase
cd skills/mlff-md-stability
cp -r ../../docs/tutorials/data/mlff-md-stability/. .    # the tutorial's input files
```
Inputs used below (`preds_scratch.npz`, `pretrained.npz`, `scratch.npz`, `nve.csv`) are in [`docs/tutorials/data/mlff-md-stability/`](data/mlff-md-stability/).

## 1. Accuracy
```bash
python scripts/mlffmd.py errors preds_scratch.npz
```
```
{
 "force_mae_meV_A": 4.077,
 "force_cosine_mean": 1.0,
 "energy_mae_meV_atom": 3.099,
 "note": "low force error does not guarantee stable MD (Beyond Force Metrics); run `stability` and `rdf` too"
}
```

## 2. Stability
```bash
python scripts/mlffmd.py stability pretrained.npz --dt-fs 0.5  # output trimmed to the keys shown
```
```
{
 "frames": 400,
 "bonds": 2,
 "max_deviation_A": 0.0888,
 "stable": true,
 "simulated_time_ps": 0.1995
}
```
```bash
python scripts/mlffmd.py stability scratch.npz --dt-fs 0.5  # output trimmed to the keys shown
```
```
{
 "max_deviation_A": 1.9818,
 "stable": false,
 "collapse_frame": 284,
 "collapse_time_ps": 0.142
}
```

## 3. Energy conservation
```bash
python scripts/mlffmd.py drift nve.csv --time t_ps --energy etot_eV --atoms 3
```
```
{
 "drift_meV_atom_ps": 0.6991,
 "fluctuation_meV_atom": 0.1629,
 "span_ps": 19.900000000000002,
 "note": "NVE only; a drift of order 1 meV/atom/ps or more signals non-conservative forces or too large a time step"
}
```

A good force MAE (step 1) says nothing about the collapse in step 2; report both.
