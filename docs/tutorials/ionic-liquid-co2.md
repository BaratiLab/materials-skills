---
title: "ionic-liquid-co2"
parent: "Discover: polymers and CO2 solvents"
grand_parent: Tutorials
nav_order: 4
---

# Tutorial: CO2 in ionic liquids (ion-grouped splits and unit checks)

**Skill:** [`ionic-liquid-co2`](https://github.com/BaratiLab/materials-skills/tree/main/skills/ionic-liquid-co2) · **Source:**
- Yue Jian, Yuyang Wang, Amir Barati Farimani, *Predicting CO2 Absorption in Ionic Liquids with Molecular Descriptors and Explainable Graph Neural Networks*, arXiv 2022, [arXiv:2210.01120](https://arxiv.org/abs/2210.01120)

Ionic-liquid data repeat each liquid at many temperatures and pressures and reuse a few ions, so the way a table is split decides what a model score means. This tutorial uses **30 real ionic liquids** (six cations combined with five anions, written as SMILES) and runs the parts of the skill that need no measured solubility: parsing, charge balance, molar mass, unit conversion and ion-grouped splits with their leakage counts. The skill's `baseline` and `fragments` commands need CO2 solubilities, and this repository has no measured ionic-liquid solubility table (the lab's dataset is not public), so they are described at the end and not run.

## Use cases
- **Check the salt:** cation and anion, formal charges, neutrality and molar mass from one SMILES
- **Convert units:** mole fraction to molality (mol CO2 per kg of liquid)
- **Honest splits:** folds grouped by liquid, cation or anion, with the number of test rows that still share an ion with training

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill ionic-liquid-co2
pip install rdkit numpy
cd skills/ionic-liquid-co2
```

## 1. Parse and convert

```bash
python scripts/ilco2.py parse 'CCCCn1cc[n+](C)c1.F[B-](F)(F)F'      # 1-butyl-3-methylimidazolium tetrafluoroborate
```
```
{
 "cation": "CCCCn1cc[n+](C)c1",
 "anion": "F[B-](F)(F)F",
 "charges": [
  1,
  -1
 ],
 "net_charge": 0,
 "neutral": true,
 "molar_mass_g_mol": 226.026,
 "canonical": "CCCCn1cc[n+](C)c1.F[B-](F)(F)F"
}
```

A cation without its anion is rejected:

```bash
python scripts/ilco2.py parse 'CCCC[P+](CCCC)(CCCC)CCCC'      # tetrabutylphosphonium without its anion
```
```
error: an ionic liquid needs at least one cation and one anion fragment
```

```bash
python scripts/ilco2.py units --x 0.35 --il 'CCCCn1cc[n+](C)c1.F[B-](F)(F)F'
```
```
{
 "x_co2": 0.35,
 "molality_mol_kg": 2.3823,
 "il_molar_mass": 226.026
}
```

A CO2 mole fraction of 0.35 in this liquid (molar mass 226.0 g/mol) is 2.38 mol CO2 per kg of liquid.

## 2. A table of real ionic liquids
Six cations (1-ethyl-, 1-butyl- and 1-hexyl-3-methylimidazolium, butylpyridinium, butyltrimethylammonium, tetrabutylphosphonium) times five anions (tetrafluoroborate, hexafluorophosphate, acetate, bis(triflyl)imide, triflate):

```bash
python - <<'PY'
cations = ["CCCCn1cc[n+](C)c1", "CCCCCCn1cc[n+](C)c1", "CCn1cc[n+](C)c1", "CCCC[n+]1ccccc1", "CCCC[N+](C)(C)C", "CCCC[P+](CCCC)(CCCC)CCCC"]
anions = ["F[B-](F)(F)F", "F[P-](F)(F)(F)(F)F", "CC(=O)[O-]", "O=S(=O)(C(F)(F)F)[N-]S(=O)(=O)C(F)(F)F", "O=S(=O)([O-])C(F)(F)F"]
open("il.csv", "w").write("smiles\n" + "\n".join(c + "." + a for c in cations for a in anions) + "\n")
PY
wc -l il.csv; head -3 il.csv
```
```
      31 il.csv
smiles
CCCCn1cc[n+](C)c1.F[B-](F)(F)F
CCCCn1cc[n+](C)c1.F[P-](F)(F)(F)(F)F
```

## 3. Split by liquid, then by ion

```bash
python scripts/ilco2.py split il.csv --smiles smiles --by il --k 5 --out folds.csv
```
```
{
 "by": "il",
 "k": 5,
 "rows": 30,
 "fold_sizes": [
  6,
  6,
  6,
  6,
  6
 ],
 "test_rows_sharing_il_with_train": 0,
 "test_rows_sharing_cation_with_train": 30,
 "test_rows_sharing_anion_with_train": 30,
 "note": "grouping by IL still shares ions across folds; group by cation or anion to test new ions",
 "out": "folds.csv"
}
```

```bash
python scripts/ilco2.py split il.csv --smiles smiles --by anion --k 5 --out folds_anion.csv      # key fields
```
```
{
 "by": "anion",
 "fold_sizes": [
  6,
  6,
  6,
  6,
  6
 ],
 "test_rows_sharing_il_with_train": 0,
 "test_rows_sharing_cation_with_train": 30,
 "test_rows_sharing_anion_with_train": 0
}
```

Splitting by liquid keeps every row of a liquid together, but with six cations and five anions each of the 30 test rows still shares its cation and its anion with training. That tests new combinations of known ions. Splitting by anion leaves no test anion in training, so it asks the harder question of a new ion. Report which one a score refers to.

## 4. What needs your data
With a table of measured solubilities (columns `smiles, T, P, x_co2`):
```bash
python scripts/ilco2.py baseline data.csv --smiles smiles --target x_co2 --t T --p P --by il
python scripts/ilco2.py fragments data.csv --smiles smiles --target x_co2
```
`baseline` gives mean, ridge and k-NN scores on cation and anion fingerprints, temperature and pressure with liquid-grouped folds; `fragments` lists the mean solubility with and without each functional group. Neither is run here because no measured table is shipped.

## What this does not tell you
A neutral, parseable SMILES is not a stable or synthesizable liquid, and the molar mass is not its density or viscosity. A fragment difference is a correlation inside the table, not a mechanism.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a CSV with a SMILES column for the salt, written as cation and anion separated by a dot (`--smiles <column>`), a target and optionally temperature and pressure columns (`--target <column> --t <column> --p <column>`).
- **Names that are fixed:** `--smiles` defaults to `smiles`.
- **In the pipeline:** In a project, this skill fills the **triage** stage of the `solvent` flow (columns `molar_mass_g_mol`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
