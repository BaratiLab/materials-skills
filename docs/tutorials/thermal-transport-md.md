# Tutorial: MoS2 thermal transport (Green-Kubo, NEMD, interface conductance)

**Skill:** [`thermal-transport-md`](https://github.com/BaratiLab/materials-skills/tree/main/skills/thermal-transport-md) · **Sources:**
- Ke Xu et al. (incl. Amir Barati Farimani, Eric Pop), *Thermal Transport in MoS2 from Molecular Dynamics using Different Empirical Potentials*, arXiv 2018, [arXiv:1811.07336](https://arxiv.org/abs/1811.07336)
- Alexander J. Gabourie, Saurabh V. Suryavanshi, Amir Barati Farimani, Eric Pop, *Reduced Thermal Conductivity of Supported and Encased Monolayer and Bilayer MoS2*, arXiv 2020, [arXiv:2007.05032](https://arxiv.org/abs/2007.05032)
- Saurabh V. Suryavanshi, Alexander J. Gabourie, Amir Barati Farimani, Eric Pop, *Thermal Boundary Conductance of Two-Dimensional MoS2 Interfaces*, arXiv 2019, [arXiv:1901.02447](https://arxiv.org/abs/1901.02447)

The MoS2 studies hinge on post-processing choices: fit windows, flux and thickness conventions, size extrapolation. The profiles below are **synthetic** (known slopes and a 20 K interface jump) so the outputs can be checked by hand.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill thermal-transport-md
cd skills/thermal-transport-md
cp -r ../../docs/tutorials/data/thermal-transport-md/. .    # the tutorial's input files
```
Inputs used below (`nemd.csv`, `profile.csv`, `sizes.csv`) are in [`docs/tutorials/data/thermal-transport-md/`](data/thermal-transport-md/).

## 1. NEMD conductivity
```bash
python scripts/thermal.py nemd nemd.csv --flux-W-m2 1e9 --fit 0.1 0.9  # output trimmed to the keys shown
```
```
{
 "gradient_K_per_A": -0.299824,
 "r2": 0.9998,
 "kappa_W_mK": 0.3335,
 "linear": true
}
```

## 2. Interface conductance
```bash
python scripts/thermal.py tbc profile.csv --interface 50 --left 10 45 --right 55 90 --flux-W-m2 2e8
```
```
{
 "delta_T_K": 19.9885,
 "G_MW_m2K": 10.0057,
 "R_m2K_per_GW": 99.9425,
 "r2_left_right": [
  0.9984,
  0.9989
 ],
 "flux_W_m2": 200000000.0,
 "note": "2D/3D vdW interfaces typically give G below ~20-50 MW/m2 K; values far above that need a check of the jump and the flux"
}
```

## 3. Length extrapolation
Conductivities generated from 1/kappa = 1/117 + 8/(117 L):

```bash
python scripts/thermal.py size sizes.csv
```
```
{
 "kappa_inf": 117.0001,
 "slope": 0.068377,
 "r2": 1.0,
 "lengths": [
  25.0,
  50.0,
  100.0,
  200.0,
  400.0
 ],
 "note": "valid when lengths exceed the dominant phonon mean free path range; for materials with very long mean free paths (graphene, MoS2) the plot curves"
}
```

For Green-Kubo, export `compute heat/flux` to `Jx,Jy,Jz` and run `green-kubo flux.csv --dt-ps 0.01 --volume <area x thickness> --temp 300 --dir xy`.
