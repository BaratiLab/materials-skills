# Tutorial: MOFGPT and MOFormer (geometric descriptors for frameworks)

**Skill:** [`mof-design`](https://github.com/BaratiLab/materials-skills/tree/main/skills/mof-design) · **Papers:**
- Srivathsan Badrinarayanan, Rishikesh Magar, Akshay Antony, Radheesh Sharma Meda, Amir Barati Farimani, *MOFGPT: Generative Design of Metal-Organic Frameworks using Language Models*, arXiv 2025, [arXiv:2506.00198](https://arxiv.org/abs/2506.00198)
- Zhonglin Cao, Rishikesh Magar, Yuyang Wang, Amir Barati Farimani, *MOFormer: Self-Supervised Transformer model for Metal-Organic Framework Property Prediction*, arXiv 2022, [arXiv:2210.14188](https://arxiv.org/abs/2210.14188)

MOF generators and property predictors are judged on porosity and density. This skill computes those descriptors from a CIF with a grid method: geometric and probe-accessible void fraction, the largest included sphere (LCD) and the pore-limiting diameter (PLD). The three experimental MOF-5 structures from the Crystallography Open Database that ship with the skill make a self-contained example.

## Use cases
- **Filtering generated MOFs:** drop structures that are nearly nonporous or unphysically dense.
- **Describing a framework:** LCD, PLD, density and void fraction in one JSON.
- **Checking grid convergence:** the same pores at three grid spacings.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/mof-design ~/.claude/skills/   # or: npx skills add ./ --skill mof-design
pip install numpy scipy
cd skills/mof-design
```

## 1. Analyse MOF-5
424 atoms in the cell; the numbers are geometric, not adsorption data.

```bash
python scripts/mof.py analyze tests/data/MOF-5_COD1516287.cif
```
```
{
 "formula": "Zn4H12C24O13",
 "n_atoms": 424,
 "density_g_cm3": 0.594,
 "void_fraction_geometric": 0.8107,
 "accessible_fraction_probe_1.3A": 0.5255,
 "lcd_A": 15.06,
 "pld_A": 7.94,
 "grid_error_A": 0.4,
 "pore_class": "microporous (<20 A)"
}
```

## 2. Is the result converged?
The stated grid error is about one spacing. Coarse and fine grids give the same cavity and window here.

```bash
python scripts/mof.py pores tests/data/MOF-5_COD1516287.cif --spacing 0.8
```
```
{
 "formula": "Zn4H12C24O13",
 "lcd_A": 15.06,
 "pld_A": 7.94,
 "grid_error_A": 0.8
}
```
```bash
python scripts/mof.py pores tests/data/MOF-5_COD1516287.cif --spacing 0.2
```
```
{
 "formula": "Zn4H12C24O13",
 "lcd_A": 15.06,
 "pld_A": 7.94,
 "grid_error_A": 0.2
}
```

## What this does not show
- Distances use van der Waals radii; the accessible fraction depends on the probe radius you choose.
- No gas adsorption or diffusion is simulated.

Run the skill's tests with `python skills/mof-design/tests/*.py`. [← Back to the skills](../index.md)
