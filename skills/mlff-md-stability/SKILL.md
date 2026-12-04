---
name: mlff-md-stability
description: Judge a machine-learned force field by what MD needs, not only force error. Computes energy and force MAE, bond-deviation stability and time to collapse, NVE energy drift, RDF difference against a reference trajectory, and force smoothness |dF|/|dx|. Use when comparing pretrained and from-scratch MLFFs (GemNet, MACE, denoise or masked pretraining) or deciding whether an MLFF can run production MD. numpy; ase.
---

# MLFF: accuracy is not stability

The lab's interatomic-potential work keeps finding the same thing. Beyond Force Metrics (Maheshwari, Tang, Ock, Kolluru, Barati Farimani, Kitchin, arXiv 2506.14850): GemNet-T trained on
MD17 from scratch and after OC20 pretraining both reach ~5 meV/A force MAE, yet the pretrained model runs up to three times longer before the simulation breaks, and its forces respond
more smoothly to small geometric changes. Denoise pretraining (Wang, Xu, Li, Barati Farimani, arXiv 2303.02216) and masked pretraining for neural potentials (Zhang, Li, Barati Farimani, arXiv 2402.15921)
improve accuracy and data efficiency; GAMD (Li, Meidani, Yadav, Barati Farimani, arXiv 2112.03383) runs MD with a graph network. This skill measures what those papers measure,
so a new model is judged on stability and structure as well as error.

## Workflow
1. **Accuracy.** Save predictions as `.npz` (`E_true`, `E_pred`, `F_true`, `F_pred`, optional `n_atoms`) and run `python scripts/mlffmd.py errors preds.npz`: energy MAE per atom, force MAE, force-direction cosine.
2. **Run MD** with each model from the same starting frames, thermostat, time step and length (several seeds). Write trajectories ase can read, or `.npz` with `positions`.
3. **Stability.** `stability traj.xyz --dt-fs 0.5` finds bonds in frame 0 (1.2 x covalent radii) and reports the first frame where any of them deviates by more than 0.5 A, with the time. Report the
   distribution over seeds; a model that is "stable" for 10 ps may not be for 100 ps.
4. **Energy conservation.** For NVE runs, `drift nve.csv --time t_ps --energy etot_eV --atoms 21` gives the drift in meV/atom/ps and the fluctuation.
5. **Structure.** `rdf ref.xyz test.xyz` compares radial distribution functions with a reference (AIMD or the training method) at the same temperature and density.
6. **Smoothness.** `smoothness structure.cif --calc emt` (or `mace-mp`, or adapt to your calculator) samples small random displacements and reports |dF|/|dx| and its spread.
7. Report all of it in one table; `materials-eval` for paired comparisons across seeds.

## Checks and limits
- Never rank force fields by force MAE alone; include stability time and RDF error.
- Compare at identical MD settings; a smaller time step can hide instability.
- The 0.5 A bond criterion suits molecules; for condensed phases use RDF error and the minimum interatomic distance, and say which criterion you used.
- Stability over a short run is censored data: report "no collapse within X ps", not "stable".
- `smoothness` compares models on the same structures; the absolute value depends on the system.

## Output format
```
Model, training data, pretraining; MD settings (ensemble, T, dt, length, seeds)
Energy and force MAE; collapse time per seed (or none within X ps); NVE drift; RDF MAE; |dF|/|dx|
Verdict: usable for production MD at these settings, or not, and why
```
