# Tutorial: MatInformer and Crystal Twins (leakage-free baselines for crystal properties)

**Skill:** [`crystal-property-ml`](https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-property-ml) · **Papers:**
- Hongshuo Huang, Rishikesh Magar, Changwen Xu, Amir Barati Farimani, *Materials Informatics Transformer: A Language Model for Interpretable Materials Properties Prediction*, arXiv 2023, [arXiv:2308.16259](https://arxiv.org/abs/2308.16259)
- Rishikesh Magar, Yuyang Wang, Amir Barati Farimani, *Crystal Twins: Self-supervised Learning for Crystalline Material Property Prediction*, arXiv 2022, [arXiv:2205.01893](https://arxiv.org/abs/2205.01893)

Materials Informatics Transformer and Crystal Twins are learned models for crystal properties. Before trusting any learned model you need a split that does not leak chemical systems and a baseline it must beat. This skill builds Magpie-style composition features, splits by chemical system, reports the leakage, and trains mean, k-NN, ridge and random-forest baselines.

## Use cases
- **Honest evaluation:** hold out whole chemical systems and see how much worse the model gets.
- **A baseline to beat** before any deep model is trained.
- **Predicting candidates** after removing them from the training data.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/crystal-property-ml ~/.claude/skills/   # or: npx skills add ./ --skill crystal-property-ml
pip install numpy scikit-learn matminer      # matminer only for fetching Matbench
cd skills/crystal-property-ml
```

## 1. Fetch and audit the data
```bash
python skills/materials-data/scripts/matdata.py fetch matbench_expt_gap --out gap.csv
python skills/materials-data/scripts/matdata.py summary gap.csv --target gap_expt
python skills/materials-data/scripts/matdata.py audit gap.csv --target gap_expt --tol 0.1
```
This is Matbench `expt_gap`: 4,604 compounds with experimental band gaps in eV. The mean baseline has MAE 1.143 eV, matching the published dummy baseline (1.144). `audit` lists duplicate formulas whose labels disagree (`docs/results/data_expt_gap_audit.json`).

## 2. Split by chemical system and read the leakage report
```bash
python skills/crystal-property-ml/scripts/matml.py split gap.csv --col composition --group chemsys --out split/
python skills/crystal-property-ml/scripts/matml.py leakage split/train.csv split/test.csv --col composition
```
The split report counts shared formulas and chemical systems (`docs/results/ml_gap_split_report.json`). A random split shares both; a chemical-system split shares no system.

## 3. Cross-validate, with and without the leak
```bash
python skills/crystal-property-ml/scripts/matml.py cv gap.csv --col composition --target gap_expt --model rf --folds 5 --group none
python skills/crystal-property-ml/scripts/matml.py cv gap.csv --col composition --target gap_expt --model rf --folds 5 --group chemsys
```
| Split | Random forest MAE | Mean baseline MAE |
|---|---|---|
| Random 5-fold | 0.436 eV | 1.143 eV |
| By chemical system, 5-fold | 0.465 eV | 1.143 eV |

On one held-out chemical-system set the forest reaches 0.532 eV and k-NN 0.630 eV. `mateval.py compare` puts a paired bootstrap on that difference: the forest is ahead with a 95% interval of [−0.153, −0.046] eV. The tool warns that the interval is too narrow because rows within a system are not independent.

On `steels` (312 alloys, MPa) only 12 chemical systems exist. Splitting by system raises the forest's MAE from 97 to 129 MPa and leaves k-NN (216 MPa) barely better than the mean (221 MPa).

![Baselines](../img/fig_ml.png)

The recorded outputs are in `docs/results/` (`ml_*.json`, `eval_*.json`); `experiments/01_data_and_baselines.sh` regenerates them.

## What this does not show
- Composition features only: no structure, no learned model from the papers.
- A composition-only forest cannot extrapolate to chemistries absent from its training data (in the crystal project, it underestimates all 8 held-out wide-gap halides).

Run the skill's tests with `python skills/crystal-property-ml/tests/*.py`. [← Back to the skills](../index.md)
