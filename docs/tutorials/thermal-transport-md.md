---
title: "thermal-transport-md"
parent: "Trust: checking the simulator"
grand_parent: Tutorials
nav_order: 5
---

# Tutorial: Thermal conductivity of solid argon (Green-Kubo, NEMD, size extrapolation)

**Skill:** [`thermal-transport-md`](https://github.com/BaratiLab/materials-skills/tree/main/skills/thermal-transport-md) · **Lab background:**
- Ke Xu et al. (incl. Amir Barati Farimani, Eric Pop), *Thermal Transport in MoS2 from Molecular Dynamics using Different Empirical Potentials*, [arXiv:1811.07336](https://arxiv.org/abs/1811.07336)
- Alexander J. Gabourie, Saurabh V. Suryavanshi, Amir Barati Farimani, Eric Pop, *Reduced Thermal Conductivity of Supported and Encased Monolayer and Bilayer MoS2*, [arXiv:2007.05032](https://arxiv.org/abs/2007.05032)

Those MoS2 studies hinge on post-processing choices: fit windows, flux conventions, size extrapolation. This tutorial exercises the same choices on a system small enough to simulate in minutes: **solid argon** (Lennard-Jones, 60 K, 864 atoms and up).

The example inputs are **real LAMMPS output**, recorded in [`docs/results/thermal/`](../results/thermal/) together with the analysis ([`experiments/12_thermal_md.sh`](../../experiments/12_thermal_md.sh) is the script that made them; it takes about 10 minutes). The tutorial ships no data files of its own, and your own run only needs to write the same columns (see the last section).

## Use cases
- **Green-Kubo:** conductivity from the heat-flux autocorrelation, with the plateau window reported
- **NEMD:** conductivity from a Mueller-Plathe temperature profile, with fit window and linearity check
- **Size effects:** extrapolate NEMD conductivities to infinite length

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill thermal-transport-md
pip install numpy
cd skills/thermal-transport-md
```
The skill uses numpy only. It reads output from any MD code; LAMMPS is not needed to run it.

## 1. Green-Kubo
The script equilibrates 864 argon atoms (6x6x6 fcc cells, 60 K, zero pressure), then runs 1.6 ns in NVE and writes the three heat-flux components every 0.02 ps. It does this four times with different velocity seeds. The flux files are 3 MB each and are not stored in the repository; the analysis of each is recorded in `docs/results/thermal/`. The call for each run is:
```bash
python scripts/thermal.py green-kubo flux.csv --dt-ps 0.02 --volume <volume_A3 from run.txt> --temp 60 --dir avg --corr-ps 20 --plateau 8 18
```

```bash
# docs/results/thermal/green_kubo.json and green_kubo_seed1..4.json
```
```
{'kappa_W_mK_per_run': [0.2403, 0.2438, 0.2479, 0.2766], 'mean': 0.2521, 'std': 0.0166, 'sem': 0.0083, 'runs': 4}
seed 1 0.2403 plateau std 0.0109 plateau flat True
seed 2 0.2438 plateau std 0.0033 plateau flat True
seed 3 0.2479 plateau std 0.0096 plateau flat True
seed 4 0.2766 plateau std 0.0013 plateau flat True
```

Four independent 1.6 ns runs give 0.240, 0.244, 0.248 and 0.277 W/m K: **0.252 +/- 0.008 W/m K** (mean and standard error of the four runs). The run-to-run spread (0.017) is larger than the 0.001-0.011 spread inside each run's plateau window, which is why the skill says to average independent runs and not to trust the window alone. The standard error of the mean is 3% of the value; it says nothing about the finite size of the 864-atom cell.

## 2. NEMD at one box length
Mueller-Plathe swaps kinetic energy between a cold and a hot slab; the swapped energy per time is the heat power, and the temperature profile gives the gradient. For the shortest box (12 cells, 6.36 nm):
The input is a CSV of bin position (A) and temperature (K), plus the heat power the thermostat swapped and the cross-section area, both from the run summary (`run.txt`):

```bash
cat run.txt; head -4 profile.csv
```
```
length_A 63.600
area_A2 449.440
swap_energy_eV 16.935211
window_ps 80.0
power_eV_ps 0.211690
x_A,T_K
1.325,40.3936
3.975,39.5725
6.625,43.9128
```

```bash
python scripts/thermal.py nemd profile.csv --power-eV-ps 0.211690 --area 449.440 --two-sided --fit 0.1 0.4
```
```
{
 "gradient_K_per_A": 1.209307,
 "fit_region_A": [
  7.42,
  25.705
 ],
 "r2": 0.9983,
 "flux_W_m2": 3773192991.850525,
 "kappa_W_mK": 0.312,
 "linear": true,
 "note": "exclude the bath regions and the nonlinear zones next to them; check that kappa does not change when the fit window shrinks"
}
```

`--two-sided` divides the power by two because the heat flows both ways from the hot slab through the periodic box. The fit covers 10-40% of the box length, away from both baths; `linear: true` and `r2` of 0.998 say the profile is straight there. Shrink or move the window and confirm kappa does not change before reporting it.

## 3. Size dependence and extrapolation
The same run at four lengths gives four conductivities that rise with length, because phonons with long mean free paths are cut off by short boxes:

```bash
cat ../../docs/results/thermal/sizes.csv
```
```
L_nm,kappa
6.360,0.312
9.540,0.3796
12.720,0.3924
19.080,0.4951
```

```bash
python scripts/thermal.py size ../../docs/results/thermal/sizes.csv --length L_nm --kappa kappa
```
```
{
 "kappa_inf": 0.6398,
 "slope": 10.57216,
 "r2": 0.9504,
 "lengths": [
  6.36,
  9.54,
  12.72,
  19.08
 ],
 "note": "valid when lengths exceed the dominant phonon mean free path range; for materials with very long mean free paths (graphene, MoS2) the plot curves"
}
```

Extrapolating 1/kappa against 1/L gives **0.64 W/m K** with a fit R2 of 0.95 from only four lengths, and the conductivity is still rising at the longest box. Read it as an extrapolation, not a converged number. Each NEMD value is one run, so it has no error bar here; the Green-Kubo value (0.25) and the longest NEMD box (0.50) differ by a factor of two, and the NEMD values rise with box length, so the two methods have not converged to a common value at these sizes. The skill reports both and flags what is unconverged instead of choosing one.

## What this does not tell you
Argon with a Lennard-Jones potential at a cutoff of 8.5 A is a test system: the numbers are not a measurement of argon. The tutorial does not run an interface (`tbc`) example, because no real interface simulation is recorded in this repository; the command's help describes its inputs. The NEMD values come from single runs; repeat them with other seeds before quoting a value.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a heat-flux CSV from your Green-Kubo run, a temperature-profile CSV from your NEMD run, and a CSV of conductivities against box length.
- **Names that are fixed:** `Jx`, `Jy` and `Jz` (LAMMPS `compute heat/flux` units, not divided by volume) for `green-kubo`; `x_A` and `T_K` for `nemd` and `tbc` unless you pass `--x` and `--t`; `size` takes `--length` and `--kappa` column names. The heat power or flux, area, volume and temperature come from your run and are passed as flags.
- **In the pipeline:** This skill is a check on the trust ladder (`pipeline.py checks`) and fills no candidate column; cite its result in the report's caveats.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
