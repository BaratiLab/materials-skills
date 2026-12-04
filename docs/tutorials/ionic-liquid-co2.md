# Tutorial: CO2 in ionic liquids (ion-grouped splits and baselines)

**Skill:** [`ionic-liquid-co2`](https://github.com/BaratiLab/materials-skills/tree/main/skills/ionic-liquid-co2) · **Source:**
- Yue Jian, Yuyang Wang, Amir Barati Farimani, *Predicting CO2 Absorption in Ionic Liquids with Molecular Descriptors and Explainable Graph Neural Networks*, arXiv 2022, [arXiv:2210.01120](https://arxiv.org/abs/2210.01120)

IL data repeat each liquid at many temperatures and pressures and reuse a few ions. The 30 ILs below carry **synthetic** solubilities (acetate and fluorinated anions raise uptake by construction).

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill ionic-liquid-co2
pip install rdkit numpy
cd skills/ionic-liquid-co2
cp -r ../../docs/tutorials/data/ionic-liquid-co2/. .    # the tutorial's input files
```
Inputs used below (`il.csv`) are in [`docs/tutorials/data/ionic-liquid-co2/`](data/ionic-liquid-co2/).

## 1. Parse and convert
```bash
python scripts/ilco2.py parse 'CCCCn1cc[n+](C)c1.F[B-](F)(F)F'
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

## 2. Split by liquid, then by anion
```bash
python scripts/ilco2.py split il.csv --by il --out folds.csv  # output trimmed to the keys shown
```
```
{
 "by": "il",
 "fold_sizes": [
  24,
  24,
  24,
  24,
  24
 ],
 "test_rows_sharing_il_with_train": 0,
 "test_rows_sharing_cation_with_train": 120,
 "test_rows_sharing_anion_with_train": 120
}
```
```bash
python scripts/ilco2.py split il.csv --by anion --out folds_anion.csv  # output trimmed to the keys shown
```
```
{
 "by": "anion",
 "test_rows_sharing_anion_with_train": 0
}
```

## 3. Baselines
```bash
python scripts/ilco2.py baseline il.csv --target x_co2 --t T --p P --by il  # output trimmed to the keys shown
```
```
{
 "cv": {
  "mean": {
   "mae": 0.09388,
   "r2": -0.1045
  },
  "ridge": {
   "mae": 0.02921,
   "r2": 0.8819
  },
  "knn": {
   "mae": 0.06218,
   "r2": 0.2669
  }
 },
 "best": "ridge",
 "beats_mean": true
}
```

## 4. Fragments
```bash
python scripts/ilco2.py fragments il.csv --target x_co2  # output trimmed to the keys shown
```
```
{
 "groups": [
  {
   "group": "carboxylate",
   "rows_with": 24,
   "ils_with": 6,
   "mean_with": 0.2762,
   "mean_without": 0.1271,
   "difference": 0.149
  },
  {
   "group": "acetate",
   "rows_with": 24,
   "ils_with": 6,
   "mean_with": 0.2762,
   "mean_without": 0.1271,
   "difference": 0.149
  },
  {
   "group": "fluoroalkyl CF3",
   "rows_with": 24,
   "ils_with": 6,
   "mean_with": 0.2442,
   "mean_without": 0.1352,
   "difference": 0.109
  },
  {
   "group": "sulfonyl",
   "rows_with": 24,
   "ils_with": 6,
   "mean_with": 0.2442,
   "mean_without": 0.1352,
   "difference": 0.109
  },
  {
   "group": "bis(triflyl)imide",
   "rows_with": 24,
   "ils_with": 6,
   "mean_with": 0.2442,
   "mean_without": 0.1352,
   "difference": 0.109
  },
  {
   "group": "tetrafluoroborate",
   "rows_with": 24,
   "ils_with": 6,
   "mean_with": 0.0882,
   "mean_without": 0.1741,
   "difference": -0.086
  },
  {
   "group": "hexafluorophosphate",
   "rows_with": 24,
   "ils_with": 6,
   "mean_with": 0.0888,
   "mean_without": 0.174,
   "difference": -0.0852
  },
  {
   "group": "ammonium",
   "rows_with": 20,
   "ils_with": 5,
   "mean_with": 0.1818,
   "mean_without": 0.152,
   "difference": 0.0298
  },
  {
   "group": "phosphonium",
   "rows_with": 20,
   "ils_with": 5,
   "mean_with": 0.1799,
   "mean_without": 0.1524,
   "difference": 0.0275
  },
  {
   "group": "imidazolium",
   "rows_with": 60,
   "ils_with": 15,
   "mean_with": 0.1456,
   "mean_without": 0.1684,
   "difference": -0.0228
  },
  {
   "group": "pyridinium",
   "rows_with": 20,
   "ils_with": 5,
   "mean_with": 0.1434,
   "mean_without": 0.1597,
   "difference": -0.0162
  },
  {
   "group": "long alkyl (>= C6)",
   "rows_with": 20,
   "ils_with": 5,
   "mean_with": 0.1507,
   "mean_without": 0.1582,
   "difference": -0.0075
  }
 ]
}
```
