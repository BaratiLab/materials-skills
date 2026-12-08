---
title: matinformer
parent: Skills
nav_order: 6
---

# matinformer

Language model for interpretable materials property prediction that learns the grammar of crystallography by tokenising space-group information.

| Field | Value |
|---|---|
| Code | [hongshuh/MatInFormer](https://github.com/hongshuh/MatInFormer) |
| Pinned commit | `8c4a7f588b6c` on `master` |
| Paper | [Huang, Magar, Xu, Barati Farimani, arXiv:2308.16259](https://arxiv.org/abs/2308.16259) |
| Group | Crystals and molecules |
| README read | 2026-12-08 |

## When to use

Use this when the user wants a pretrained language model on crystals with interpretable attention.

## Get the tool

Run the script in this skill's folder. It clones the authors' repository (about 2 MB of files) into `~/.cache/materials-skills/matinformer` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Setup

```bash
conda env create -f environment.yml
```

## Usage

```bash
cd /path/to/matinformer/
python sgt/pretrain.py
python sgt/mb_train.py     # Matbench
python sgt/hoip_train.py   # hybrid organic-inorganic perovskites
```

Input is a CSV with material id, composition, space-group symbol, lattice parameters and target values, as the README tabulates.

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/hongshuh/MatInFormer#readme) if it differs. Skill source: [`skills/matinformer/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/matinformer/SKILL.md).
