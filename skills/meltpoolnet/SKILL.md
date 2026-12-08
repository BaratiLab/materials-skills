---
name: meltpoolnet
description: Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning. Use when the user wants melt pool predictions or the curated melt pool datasets. This skill points to the published tool at https://github.com/BaratiLab/MeltpoolNet; it does not reimplement it.
---

# meltpoolnet

Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning.

## Source

- Code: <https://github.com/BaratiLab/MeltpoolNet>
- Paper: [Akbari et al., Additive Manufacturing 55, 102817 (2022)](https://doi.org/10.1016/j.addma.2022.102817)

## When to use

Use this when the user wants melt pool predictions or the curated melt pool datasets.

## Setup (from the repository README)

```bash
pip install -r requirements.txt
```
Requires numpy, pandas, sklearn, XGBoost, matplotlib, scipy and hyperopt.

Data: `Data/meltpoolnet_regression.csv` (melt pool geometry) and `Data/meltpoolnet_classification.csv` (modes and defects). Code is provided as notebooks.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
