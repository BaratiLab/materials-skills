# Tutorial: Agentic water models (validation against experiment)

**Skill:** [`water-model-validation`](https://github.com/BaratiLab/materials-skills/tree/main/skills/water-model-validation) · **Source:**
- BaratiLab, *Single-Site Water AI Agents* (agent swarm with symbolic regression for a single-site water model), [GitHub](https://github.com/BaratiLab/Single-Site-Water-AI-Agents)

A model fitted to some water properties must be checked on others. Steps 1-3 use **synthetic** volume, temperature and MSD series for a 512-molecule box; step 4 grades published values.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill water-model-validation
cd skills/water-model-validation
cp -r ../../docs/tutorials/data/water-model-validation/. .    # the tutorial's input files
```
Inputs used below (`npt.csv`, `eos.csv`, `msd.csv`, `results.json`) are in [`docs/tutorials/data/water-model-validation/`](data/water-model-validation/).

## 1. Density and compressibility
```bash
python scripts/water.py density npt.csv --volume vol --molecules 512
```
```
{
 "density_g_cm3": 0.99543,
 "block_se": 6e-05,
 "n": 4000
}
```
```bash
python scripts/water.py compress npt.csv --volume vol --temp 298.15  # output trimmed to the keys shown
```
```
{
 "compressibility_per_bar": 6.031745953864441e-06,
 "method": "var(V) / (kB T <V>)"
}
```

## 2. Thermal expansion
```bash
python scripts/water.py expansion eos.csv --volume vol --temp T
```
```
{
 "expansion_per_K": 0.00014000004386150258,
 "at_K": 298.15,
 "method": "quadratic V(T), alpha = V'/V at T"
}
```

## 3. Diffusion with the finite-size correction
```bash
python scripts/water.py diffusion msd.csv --time t_ps --msd msd_A2 --box 24.9 --fit 20 90
```
```
{
 "D_pbc_1e-9_m2_s": 2.1008,
 "fit_ps": [
  20.0,
  90.0
 ],
 "yeh_hummer_correction": 0.2796,
 "diffusion_1e-9_m2_s": 2.3804,
 "viscosity_mPa_s_used": 0.89,
 "note": "use the model's own viscosity if known; the experimental value is the default"
}
```

## 4. Score a published model
These are the fresh-run values the [Single-Site-Water-AI-Agents README](https://github.com/BaratiLab/Single-Site-Water-AI-Agents) reports for its frozen candidate c34 (real numbers, not synthetic). The repository claims no diffusion result for c34, so none is scored.

```bash
python scripts/water.py compare results.json  # output trimmed to the keys shown
```
```
{
 "comparisons": [
  {
   "property": "density_g_cm3",
   "model": 0.99542,
   "experiment": 0.99705,
   "rel_error": -0.0016,
   "tol": 0.01,
   "pass": true
  },
  {
   "property": "compressibility_per_bar",
   "model": 4.435e-05,
   "experiment": 4.525e-05,
   "rel_error": -0.0199,
   "tol": 0.1,
   "pass": true
  },
  {
   "property": "expansion_per_K",
   "model": 0.0001366,
   "experiment": 0.0002572,
   "rel_error": -0.4689,
   "tol": 0.2,
   "pass": false
  }
 ],
 "passed": 2,
 "graded": 3,
 "worst": "expansion_per_K"
}
```
