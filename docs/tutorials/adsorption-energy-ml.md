---
title: "adsorption-energy-ml"
parent: "Discover: catalysts"
grand_parent: Tutorials
nav_order: 2
---

# Tutorial: CatBERTa, multimodal and explainable adsorption models (text, splits, baselines)

**Skill:** [`adsorption-energy-ml`](https://github.com/BaratiLab/materials-skills/tree/main/skills/adsorption-energy-ml) · **Papers:**
- Janghoon Ock, Chakradhar Guntuboina, Amir Barati Farimani, *Catalyst Property Prediction with CatBERTa: Unveiling Feature Exploration Strategies through Large Language Models*, arXiv 2023, [arXiv:2309.00563](https://arxiv.org/abs/2309.00563)
- Janghoon Ock, Srivathsan Badrinarayanan, Rishikesh Magar, Akshay Antony, Amir Barati Farimani, *Multimodal Language and Graph Learning of Adsorption Configuration in Catalysis*, arXiv 2024, [arXiv:2401.07408](https://arxiv.org/abs/2401.07408)
- Tirtha Vinchurkar, Janghoon Ock, Amir Barati Farimani, *Explainable Data-driven Modeling of Adsorption Energy in Heterogeneous Catalysis*, arXiv 2024, [arXiv:2405.20397](https://arxiv.org/abs/2405.20397)

CatBERTa predicts adsorption energy from a text description of the adsorbate and the surface; the multimodal model aligns that text with a graph; the explainable study asks which physical features carry the prediction. The trained models live in [hoon-ock/CatBERTa](https://github.com/hoon-ock/CatBERTa) and [hoon-ock/multi-view](https://github.com/hoon-ock/multi-view). This skill prepares the text, makes splits that do not leak, sets the baseline and runs the checks.

The table used here was **computed with this repo's own tools**: `catalyst-adsorption` relaxed five adsorbates (C, H, N, O, CO) at every site of three facets of seven metals with ASE's EMT ([`experiments/11_adsorption_dataset.sh`](../../experiments/11_adsorption_dataset.sh) reproduces it in about three minutes). EMT is a cheap model potential, so the energies are not DFT and the ranking of metals is not a catalysis result. The table is real output, with 280 rows, but it is pure metals only: there is no alloy diversity, which limits what the models can learn (the steps below show where).

## Use cases
- **Inputs for a language model:** three-section text from a table or a structure
- **Honest evaluation:** OC20-style out-of-distribution splits with a leakage count; grouped baselines with EwT
- **Explanation and ranking:** permutation importance; error on energy differences against error on energies

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill adsorption-energy-ml
pip install numpy
cd skills/adsorption-energy-ml
cp ../../docs/results/adsorption_table.csv systems.csv    # 280 EMT adsorption energies: adsorbate, bulk, miller, site, energy
```

## 1. Write the text

```bash
head -4 systems.csv
```
```
adsorbate,bulk,miller,site,energy
*C,Ag,100,Ag Ag Ag Ag,-3.6543
*C,Ag,100,Ag Ag,-3.4783
*C,Ag,100,Ag,-3.3313
```

```bash
python scripts/adsml.py text-table systems.csv --out texts.csv
```
```
{
 "rows": 280,
 "invalid": 0,
 "out": "texts.csv",
 "example": "*C</s>Ag (1 0 0)</s>no configuration"
}
text
*C</s>Ag (1 0 0)</s>no configuration
*C</s>Ag (1 0 0)</s>no configuration
```

Every site of a facet of one metal gets the same string, for example `*C</s>Ag (1 0 0)</s>no configuration`: the text names the adsorbate, the bulk and the facet, and fills the third section from `connections` (the neighbour list), which this table does not have. With relaxed structures, `adsml.py text adslab.cif` writes that section. For a pure-metal table the text cannot tell two sites apart, so a language model would see the same input for rows with different energies.

## 2. Split by adsorbate and bulk

```bash
python scripts/adsml.py split systems.csv --by both --test-frac 0.2 --seed 0 --out split.csv
```
```
{
 "by": "both",
 "n_train": 145,
 "splits": {
  "id": {
   "n": 47,
   "adsorbates_seen_in_train": 47,
   "bulks_seen_in_train": 47
  },
  "ood_ads": {
   "n": 48,
   "adsorbates_seen_in_train": 0,
   "bulks_seen_in_train": 48
  },
  "ood_cat": {
   "n": 32,
   "adsorbates_seen_in_train": 32,
   "bulks_seen_in_train": 0
  },
  "ood_both": {
   "n": 8,
   "adsorbates_seen_in_train": 0,
   "bulks_seen_in_train": 0
  }
 },
 "held_out_adsorbates": [
  "*N"
 ],
 "held_out_bulks": [
  "Pt"
 ],
 "leakage_rows": 0,
 "note": "report every OOD split separately; an ID-only number overstates how a model transfers to new surfaces",
 "out": "split.csv"
}
```

The split holds out the adsorbate `*N` and the bulk `Pt` as out-of-distribution groups. `ood_ads` rows have an adsorbate that never occurs in training, `ood_cat` rows a bulk that never occurs, `ood_both` both, and `leakage_rows` is 0. Report every OOD split separately: an in-distribution number overstates how a model transfers to a new surface.

## 3. The baseline to beat, grouped by bulk

```bash
python scripts/adsml.py cv systems.csv --target energy --group bulk
```
```
{
 "target": "energy",
 "group": "bulk",
 "folds": 5,
 "n": 280,
 "n_features": 27,
 "cv": {
  "mean": {
   "mae": 1.002,
   "rmse": 1.2625,
   "ewt_0.02": 0.0,
   "within_0.1": 0.0
  },
  "ridge": {
   "mae": 0.0928,
   "rmse": 0.1261,
   "ewt_0.02": 0.1464,
   "within_0.1": 0.6679
  },
  "knn": {
   "mae": 0.0864,
   "rmse": 0.1134,
   "ewt_0.02": 0.1643,
   "within_0.1": 0.6857
  }
 },
 "beats_mean": true,
 "best": "knn",
 "note": "grouped folds keep every row of a held-out group out of training; EwT_0.02 is the OC20 'energy within threshold' (|error| < 0.02 eV)"
}
```

Grouped by bulk, every metal is held out in turn. The mean baseline is off by 1.00 eV on average, ridge regression on the named features by 0.093 eV and k-nearest neighbours by 0.086 eV, so the features do carry signal (`beats_mean` is true). Only about 15% of ridge predictions are within the OC20 threshold of 0.02 eV.

## 4. Which features carry the prediction

```bash
python scripts/adsml.py importance systems.csv --target energy --group bulk --folds 4      # the eight largest MAE increases
```
```
baseline_mae 0.091
ads_n_atoms             0.5647
ads_n_C                 0.5584
ads_n_O                 0.4969
ads_n_N                 0.4382
ads_binding_valence     0.4053
ads_n_H                 0.2094
ads_binding_X           0.033
site_coordination       0.0314
```

The eight largest increases in held-out error when a feature is shuffled are all adsorbate features (how many atoms and which elements it has, and its binding valence), followed by the site's electronegativity and coordination at about 0.03 eV. That is physical: across seven metals the adsorbate sets most of the energy, and the metals are similar to one another in EMT. A table with alloys, which this repo does not have, would be needed to see the site features matter more.

## 5. Differences, not only energies
`delta` asks whether errors cancel when two configurations of one system are compared. It needs a true column and a predicted column. This repo's recorded results hold CO on the fcc(111) surface of six metals computed with two calculators, MACE-MP-0 and EMT ([`docs/results/adsorption/`](../results/adsorption/)). Treat MACE-MP-0 as the reference and EMT as the cheap model whose errors we want to understand:

```bash
# pair each CO site's EMT energy with its MACE-MP-0 energy from the recorded runs (builds co_pairs.csv), then:
python scripts/adsml.py delta co_pairs.csv --true mace_mp0 --pred emt --key metal
```
```
18 CO site energies, same sites from both calculators
{
 "n_rows": 18,
 "n_pairs": 18,
 "mae_energy": 0.7638,
 "mae_energy_difference": 0.2097,
 "ordering_accuracy": 0.7778,
 "error_cancellation": true,
 "note": "independent errors would give a difference MAE near sqrt(2) x the energy MAE; less means systematic errors cancel within a system (CatBERTa's observation)"
}
```

EMT and MACE-MP-0 disagree by 0.76 eV on average for the same CO site, but the error on the energy *difference* between two sites of one metal is 0.21 eV, well under the 1.08 eV (sqrt 2 times 0.76) that independent errors would give. The cheap model's error is mostly a per-metal offset, which cancels when sites are compared, and it orders 78% of site pairs correctly. This is the effect CatBERTa reports for its own predictions. Here neither number is a measurement of accuracy against experiment or DFT: MACE-MP-0 is a reference only in the sense that it is the other calculator.

## Limits
- One reference scheme per table; OC20 references to H2O, H2, CO and N2.
- Random splits leak through shared bulks; report every OOD split.
- The text keeps neighbour lists only, so distinct geometries can share a string.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a CSV of adsorption systems with their energies.
- **Names that are fixed:** `adsorbate`, `bulk`, `miller` and `connections` for `text-table`; the target and grouping columns for `cv`, `split` and `importance` are named with `--target` and `--group`; `delta` takes any true and predicted columns and a `--key` column.
- **In the pipeline:** In a project, this skill fills the **adsorb** stage of the `catalyst` flow (columns `e_ads_eV`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
