---
name: meltpoolnet
description: Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning. Use when the user wants melt pool predictions or the curated melt pool datasets. Wraps the published tool at https://github.com/BaratiLab/MeltpoolNet.
---

# meltpoolnet

Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning.

## Source

- Code: <https://github.com/BaratiLab/MeltpoolNet>
- Paper: [Akbari et al., Additive Manufacturing 55, 102817 (2022)](https://doi.org/10.1016/j.addma.2022.102817)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants melt pool predictions or the curated melt pool datasets.

## Setup

```bash
pip install -r requirements.txt
```
Requires numpy, pandas, sklearn, XGBoost, matplotlib, scipy and hyperopt.

Data: `Data/meltpoolnet_regression.csv` (melt pool geometry) and `Data/meltpoolnet_classification.csv` (modes and defects). Code is provided as notebooks.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
