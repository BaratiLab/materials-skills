---
title: pretrain-roost
parent: Skills
nav_order: 22
---

# pretrain-roost

Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs.

| Field | Value |
|---|---|
| Code | [hongshuh/PretrainRoost](https://github.com/hongshuh/PretrainRoost) |
| License | MIT |
| Paper | [Huang, Magar, Barati Farimani, Pretraining strategies for structure agnostic material property prediction, J. Chem. Inf. Model. (2024)](https://doi.org/10.1021/acs.jcim.3c00919) |
| Group | Crystals and molecules |
| README read | 2026-12-08 |

## When to use

Use this when the user wants a pretrained composition model (no structure needed).

## Setup

```bash
conda env create -f environment.yml
```

## Usage

```bash
cd /path/to/pretrain_roost/
python roost-pretrain_config_ssl.py
```

Configs are `config.yaml` and `config_ssl.yaml`; element embeddings are in `el-embeddings`.

## Limitations

- The README does not cite a paper. The link above is matched by repository owner, authors and topic (composition-only, structure-agnostic pretraining), not stated by the authors; confirm with them before citing it as the source of this code.

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/hongshuh/PretrainRoost#readme) if it differs. Skill source: [`skills/pretrain-roost/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/pretrain-roost/SKILL.md).
