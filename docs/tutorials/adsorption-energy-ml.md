# Tutorial: CatBERTa, multimodal and explainable adsorption models (text, splits, baselines)

**Skill:** [`adsorption-energy-ml`](https://github.com/BaratiLab/materials-skills/tree/main/skills/adsorption-energy-ml) · **Papers:**
- Janghoon Ock, Chakradhar Guntuboina, Amir Barati Farimani, *Catalyst Property Prediction with CatBERTa: Unveiling Feature Exploration Strategies through Large Language Models*, arXiv 2023, [arXiv:2309.00563](https://arxiv.org/abs/2309.00563)
- Janghoon Ock, Srivathsan Badrinarayanan, Rishikesh Magar, Akshay Antony, Amir Barati Farimani, *Multimodal Language and Graph Learning of Adsorption Configuration in Catalysis*, arXiv 2024, [arXiv:2401.07408](https://arxiv.org/abs/2401.07408)
- Tirtha Vinchurkar, Janghoon Ock, Amir Barati Farimani, *Explainable Data-driven Modeling of Adsorption Energy in Heterogeneous Catalysis*, arXiv 2024, [arXiv:2405.20397](https://arxiv.org/abs/2405.20397)

CatBERTa predicts adsorption energy from a text description of the adsorbate and the surface; the multimodal model aligns that text with a graph; the explainable study asks which physical features carry the prediction. The trained models live in [hoon-ock/CatBERTa](https://github.com/hoon-ock/CatBERTa) and [hoon-ock/multi-view](https://github.com/hoon-ock/multi-view). This skill prepares the text, makes splits that do not leak, sets the baseline and runs the checks. The table used here is **synthetic** (a known linear model of site electronegativity, coordination and adsorbate, plus noise), so the right answers are known; replace it with OC20 or your own energies.

## Use cases
- **Inputs for a language model:** three-section text from a table or a structure
- **Honest evaluation:** OC20-style out-of-distribution splits with a leakage count; grouped baselines with EwT
- **Explanation and ranking:** permutation importance; error on energy differences against error on energies

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/adsorption-energy-ml ~/.claude/skills/   # or: npx skills add ./ --skill adsorption-energy-ml
pip install numpy ase
cd skills/adsorption-energy-ml
cp -r ../../docs/tutorials/data/adsorption-energy-ml/. .    # the tutorial's input files
```
Inputs used below (`systems.csv`, `preds.csv`) are in [`docs/tutorials/data/adsorption-energy-ml/`](data/adsorption-energy-ml/). **The energies are synthetic**: generated from a formula on real alloy names so that the importance ranking has a known answer. They are not DFT and not CatBERTa's data.

## 1. Write the text
```bash
python scripts/adsml.py text-table systems.csv --out texts.csv
```
```
{
 "rows": 840,
 "invalid": 0,
 "out": "texts.csv",
 "example": "*CO</s>Pt3Pd (1 1 1)</s>no configuration"
}
```

## 2. Split by adsorbate and bulk
```bash
python scripts/adsml.py split systems.csv --by both --test-frac 0.2 --seed 0 --out split.csv  # output trimmed to the keys shown
```
```
{
 "n_train": 414,
 "splits": {
  "id": {
   "n": 126,
   "adsorbates_seen_in_train": 126,
   "bulks_seen_in_train": 126
  },
  "ood_ads": {
   "n": 135,
   "adsorbates_seen_in_train": 0,
   "bulks_seen_in_train": 135
  },
  "ood_cat": {
   "n": 132,
   "adsorbates_seen_in_train": 132,
   "bulks_seen_in_train": 0
  },
  "ood_both": {
   "n": 33,
   "adsorbates_seen_in_train": 0,
   "bulks_seen_in_train": 0
  }
 },
 "held_out_adsorbates": [
  "*O"
 ],
 "held_out_bulks": [
  "Ag3Cu",
  "Co3Cu",
  "Co3Pt",
  "Cu3Au",
  "Cu3Pd",
  "Cu3Pt",
  "Ni3Co",
  "Ni3Cu",
  "Ni3Pd",
  "Pd3Co",
  "Pt3Rh"
 ],
 "leakage_rows": 0
}
```

## 3. The baseline to beat, grouped by bulk
```bash
python scripts/adsml.py cv systems.csv --target energy --group bulk  # output trimmed to the keys shown
```
```
{
 "n": 840,
 "n_features": 27,
 "cv": {
  "mean": {
   "mae": 0.4292,
   "rmse": 0.5205,
   "ewt_0.02": 0.0262,
   "within_0.1": 0.1298
  },
  "ridge": {
   "mae": 0.0386,
   "rmse": 0.0487,
   "ewt_0.02": 0.3202,
   "within_0.1": 0.9607
  },
  "knn": {
   "mae": 0.0782,
   "rmse": 0.1063,
   "ewt_0.02": 0.1988,
   "within_0.1": 0.7131
  }
 },
 "best": "ridge",
 "beats_mean": true
}
```

## 4. Which features carry the prediction
```bash
python scripts/adsml.py importance systems.csv --target energy --group bulk --folds 4  # output trimmed to the keys shown
```
```
{
 "baseline_mae": 0.0385,
 "importance_mae_increase": [
  {
   "feature": "ads_n_H",
   "delta_mae": 0.2958
  },
  {
   "feature": "site_mean_X",
   "delta_mae": 0.2653
  },
  {
   "feature": "ads_n_atoms",
   "delta_mae": 0.2396
  },
  {
   "feature": "site_coordination",
   "delta_mae": 0.1014
  },
  {
   "feature": "ads_n_N",
   "delta_mae": 0.0812
  },
  {
   "feature": "ads_n_C",
   "delta_mae": 0.0602
  },
  {
   "feature": "ads_n_O",
   "delta_mae": 0.053
  },
  {
   "feature": "ads_binding_X",
   "delta_mae": 0.0339
  },
  {
   "feature": "site_range_row",
   "delta_mae": 0.0051
  },
  {
   "feature": "ads_binding_valence",
   "delta_mae": 0.0033
  },
  {
   "feature": "site_range_Z",
   "delta_mae": 0.002
  },
  {
   "feature": "site_mean_row",
   "delta_mae": 0.0019
  },
  {
   "feature": "site_mean_r_atomic",
   "delta_mae": 0.0005
  },
  {
   "feature": "site_mean_Z",
   "delta_mae": 0.0005
  },
  {
   "feature": "bulk_mean_X",
   "delta_mae": 0.0004
  }
 ]
}
```

The synthetic energy depends on the site's electronegativity, its coordination and the adsorbate; the ranking should recover those groups.

## 5. Differences, not only energies
`preds.csv` adds a model with a systematic offset per bulk, the kind of error CatBERTa found cancels when comparing configurations.

```bash
python scripts/adsml.py delta preds.csv --true energy --pred pred --key bulk
```
```
{
 "n_rows": 840,
 "n_pairs": 5880,
 "mae_energy": 0.2173,
 "mae_energy_difference": 0.0343,
 "ordering_accuracy": 0.9867,
 "error_cancellation": true,
 "note": "independent errors would give a difference MAE near sqrt(2) x the energy MAE; less means systematic errors cancel within a system (CatBERTa's observation)"
}
```

## Limits
- One reference scheme per table; OC20 references to H2O, H2, CO and N2.
- Random splits leak through shared bulks; report every OOD split.
- The text keeps neighbour lists only, so distinct geometries can share a string.
