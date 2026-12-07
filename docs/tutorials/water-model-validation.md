---
title: "water-model-validation"
parent: "Trust: checking the simulator"
grand_parent: Tutorials
nav_order: 4
---

# Tutorial: Agentic water models (validation against experiment)

**Skill:** [`water-model-validation`](https://github.com/BaratiLab/materials-skills/tree/main/skills/water-model-validation) · **Source:**
- BaratiLab, *Single-Site Water AI Agents* (agent swarm with symbolic regression for a single-site water model), [GitHub](https://github.com/BaratiLab/Single-Site-Water-AI-Agents)

A model fitted to some water properties must be checked on others. Part A runs the skill on a **recorded LAMMPS simulation of the standard SPC/E water model** (512 molecules, 298.15 K, 1 bar), scored against experiment. Part B grades the **published** numbers of the single-site model c34. No data are synthetic.

The simulation outputs are committed in [`docs/results/water/`](../results/water/): `npt.csv` (the volume series), `eos.csv` (volumes at seven temperatures), `msd.csv` (oxygen mean-square displacement) and `run.txt` (box length and run lengths). The skill reads those tables; it does not care which program wrote them. [`experiments/13_water_spce.sh`](../../experiments/13_water_spce.sh) is the example producer and takes about 1.5 hours on 10 cores, but nothing in the tutorial needs it.

## Use cases
- **Density and compressibility:** from the volume series of an NPT run, with block error
- **Thermal expansion:** from volumes at several temperatures
- **Diffusion:** from the oxygen MSD with the finite-size correction
- **A scored comparison:** relative error against experiment with a tolerance per property

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill water-model-validation
cd skills/water-model-validation
```
The skill itself uses only the Python standard library. The inputs are `docs/results/water/npt.csv`, `eos.csv` and `msd.csv`.

## Part A. SPC/E water, simulated here
The recorded run has 512 rigid SPC/E molecules (9 A cutoff, PPPM long-range electrostatics, SHAKE, 1 fs step) and runs: a 100 ps equilibration then 400 ps of NPT at 298.15 K and 1 bar (volume every 0.1 ps), seven further NPT runs at 278, 288, 298.15, 308, 318, 328 and 338 K (the mean volume of the last part of each run), and a 200 ps NVT run (oxygen positions every 0.5 ps, MSD averaged over time origins out to 100 ps). The experimental reference values the skill compares with:

```bash
python scripts/water.py reference      # experimental water at 298.15 K and 1 bar, with sources (five of the values shown)
```
```
density_g_cm3 0.99705 - IAPWS-95 (Wagner and Pruss 2002)
compressibility_per_bar 4.525e-05 - IAPWS-95; Kell 1975
expansion_per_K 0.0002572 - IAPWS-95; Kell 1975
diffusion_1e-9_m2_s 2.299 - Mills 1973
viscosity_mPa_s 0.89 - IAPWS 2008
```

### 1. Density and compressibility

```bash
python scripts/water.py density npt.csv --volume vol --molecules 512
python scripts/water.py compress npt.csv --volume vol --temp 298.15
```
```
{
 "density_g_cm3": 0.99734,
 "block_se": 0.00074,
 "n": 4000
}
{
 "compressibility_per_bar": 4.231633285573018e-05,
 "method": "var(V) / (kB T <V>)",
 "n": 4000,
 "note": "needs long NPT sampling with a correct barostat (not Berendsen)"
}
```

The density is **0.9973 g/cm3** (block standard error 0.0007), 0.03% above experiment. The compressibility from the volume fluctuations is 4.23e-5 per bar, 6.5% below experiment. Compressibility from fluctuations needs long runs and a correct barostat, as the skill's note says.

### 2. Thermal expansion

```bash
python scripts/water.py expansion eos.csv --volume vol --temp T
```
```
T,vol
278.0,15219.7061
288.0,15271.9494
298.15,15338.4122
308.0,15424.4766
318.0,15521.1529
328.0,15615.9526
338.0,15723.3792
{
 "expansion_per_K": 0.0004869617732041041,
 "at_K": 298.15,
 "method": "quadratic V(T), alpha = V'/V at T"
}
```

The seven volumes rise by 3.3% over 60 K, and a quadratic fit gives an expansion coefficient of 4.9e-4 per K at 298.15 K, about 1.9 times the experimental value. It is a derivative of seven volume averages from one short run each, so it is the least reliable number here; see the comparison below.

### 3. Diffusion with the finite-size correction

```bash
python scripts/water.py diffusion msd.csv --time t_ps --msd msd_A2 --box 24.766 --fit 10 60      # box_A from run.txt
```
```
{
 "D_pbc_1e-9_m2_s": 2.3772,
 "fit_ps": [
  10.0,
  60.0
 ],
 "yeh_hummer_correction": 0.2811,
 "diffusion_1e-9_m2_s": 2.6583,
 "viscosity_mPa_s_used": 0.89,
 "note": "use the model's own viscosity if known; the experimental value is the default"
}
```

The MSD slope between 10 and 60 ps gives 2.38e-9 m2/s in the periodic box; the Yeh-Hummer correction adds 0.28e-9 m2/s for the box length (2.48 nm) and the viscosity, giving **2.66e-9 m2/s**. The correction is still 12% of the result because the box is small. The skill uses the experimental viscosity (0.89 mPa s) unless you pass the model's own with `--viscosity`.

### 4. Score it

```bash
python scripts/water.py compare spce_results.json
```
```
{
 "comparisons": [
  {
   "property": "density_g_cm3",
   "model": 0.99734,
   "experiment": 0.99705,
   "rel_error": 0.0003,
   "tol": 0.01,
   "pass": true
  },
  {
   "property": "compressibility_per_bar",
   "model": 4.231633285573018e-05,
   "experiment": 4.525e-05,
   "rel_error": -0.0648,
   "tol": 0.1,
   "pass": true
  },
  {
   "property": "expansion_per_K",
   "model": 0.0004869617732041041,
   "experiment": 0.0002572,
   "rel_error": 0.8933,
   "tol": 0.2,
   "pass": false
  }
 ],
 "passed": 2,
 "graded": 3,
 "worst": "expansion_per_K"
}
```

Two of three properties pass: the density is within its 1% tolerance, the compressibility within 10%, and the expansion coefficient (+89%) fails. `spce_results.json` is the three numbers from steps 1 and 2 in the file format `compare` reads. The verdict is a statement about this 512-molecule, 500 ps run, not about SPC/E in general; the expansion coefficient in particular needs longer runs at each temperature.

## Part B. A published model
These are the fresh-run values the [Single-Site-Water-AI-Agents README](https://github.com/BaratiLab/Single-Site-Water-AI-Agents) reports for its frozen candidate c34 (published numbers, not computed here). The repository claims no diffusion result for c34, so none is scored.

```bash
python scripts/water.py compare results.json
```
```
{"density_g_cm3": 0.99542, "compressibility_per_bar": 4.435e-05, "expansion_per_K": 0.0001366}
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

c34 passes density and compressibility and fails the expansion coefficient, whose value is about half of experiment. That is a model fitted to some properties and tested on others, which is what this skill is for.

## What this does not tell you
Finite-size effects can be large for a 512-molecule box, and the tolerances are the skill's defaults, so a pass is a screening result. A single run has no error bar except the block error of the density: repeat with other seeds before quoting a number.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a volume series (`density npt.csv --volume <column> --molecules <n>`), a temperature scan (`expansion eos.csv --volume <column> --temp <column>`), an MSD file (`diffusion msd.csv --time <column> --msd <column> --box <A>`), or a results JSON of properties.
- **Names that are fixed:** in the results JSON for `compare`: `density_g_cm3`, `compressibility_per_bar`, `expansion_per_K`, `diffusion_1e-9_m2_s`, `hvap_kJ_mol` (only those you have).
- **In the pipeline:** This skill is a check on the trust ladder (`pipeline.py checks`) and fills no candidate column; cite its result in the report's caveats.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
