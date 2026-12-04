# Tutorial: Deep learning phase segregation (Cahn-Hilliard statistics)

**Skill:** [`phase-field`](https://github.com/BaratiLab/materials-skills/tree/main/skills/phase-field) · **Source:**
- Amir Barati Farimani, Joseph Gomes, Rishi Sharma, Franklin L. Lee, Vijay S. Pande, *Deep Learning Phase Segregation*, arXiv 2018, [arXiv:1803.08993](https://arxiv.org/abs/1803.08993)

The paper judged its generative model by phase fraction, perimeter and free energy of the segregated field. These commands produce reference fields and the same statistics.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill phase-field
pip install numpy
cd skills/phase-field
```

## 1. Regime
```bash
python scripts/phase.py spinodal --c0 -0.3
```
```
{
 "c0": -0.3,
 "f''(c0)": -0.73,
 "inside_spinodal": true,
 "spinodal_c": [
  -0.57735,
  0.57735
 ],
 "binodal_c": [
  -1.0,
  1.0
 ],
 "regime": "spinodal decomposition (spontaneous)",
 "phase_fraction_at_equilibrium": 0.35
}
```

## 2. Simulate
```bash
python scripts/phase.py simulate --n 96 --c0 -0.3 --steps 3000 --dt 0.05 --snap 100 --seed 0 --out run.npz
```
```
{
 "out": "run.npz",
 "snapshots": 31,
 "final": {
  "mean_c": -0.299736,
  "area_fraction_plus": 0.309896,
  "interface_length": 1562,
  "length_scale": 13.566373,
  "free_energy": 1124.143093,
  "c_range": [
   -0.9826175920590203,
   1.035325913654006
  ],
  "frame": 30,
  "time": 150.0,
  "mass_drift": 0.0,
  "mass_conserved": true,
  "separated": true
 }
}
```

## 3. Coarsening
```bash
python scripts/phase.py coarsen run.npz --from 0.3
```
```
{
 "alpha": 0.1878,
 "expected": "1/3 (Lifshitz-Slyozov, diffusive coarsening)",
 "fit_times": [
  45.0,
  150.0
 ],
 "L_first_last": [
  10.824,
  13.566
 ],
 "consistent_with_1_3": false,
 "note": "early times are not in the scaling regime; small boxes saturate when L reaches ~1/4 of the box"
}
```

Check `consistent_with_1_3` before quoting an exponent: a short run on a small grid is still in early coarsening and the script reports a miss instead of hiding it.

## 4. Compare two realisations
Run the same quench with another noise seed. A surrogate should match statistics, not pixels, when its noise differs from the reference:

```bash
python scripts/phase.py simulate --n 96 --c0 -0.3 --steps 3000 --dt 0.05 --snap 3000 --seed 5 --out other.npz  # output trimmed to the keys shown
```
```
{
 "snapshots": 2
}
```
```bash
python scripts/phase.py compare run.npz other.npz
```
```
{
 "area_fraction_rel_error": 0.00385,
 "interface_length_rel_error": 0.00128,
 "free_energy_rel_error": 0.00057,
 "pixel_agreement": 0.55935,
 "mean_c_difference": 0.000902,
 "note": "statistical agreement (fraction, perimeter, energy) is the fair test for a chaotic process; pixel agreement only for the same initial condition"
}
```
