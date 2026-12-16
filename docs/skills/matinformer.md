---
title: matinformer
parent: Skills
nav_order: 7
---

# matinformer

Language model for interpretable materials property prediction that learns the grammar of crystallography by tokenizing space-group information.

| Field | Value |
|---|---|
| Code | [hongshuh/MatInFormer](https://github.com/hongshuh/MatInFormer) |
| Pinned commit | `8c4a7f588b6c` on `master` |
| Paper | [Huang, Magar, Xu, Barati Farimani, arXiv:2308.16259](https://arxiv.org/abs/2308.16259) |
| Group | Crystals and molecules |
| README read | 2026-12-08 |

## When to use

Use this when the user wants a pretrained language model on crystals with interpretable attention.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Which space group explains why this model predicts a higher formation energy? I want attention maps."
- "Train a language model on crystals that tokenizes space-group information and shows interpretable attention."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 2 MB of files) into `~/.cache/materials-skills/matinformer` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The environment file is an export from Linux, so expect `conda env create` to work only on Linux. Not tested.

## Setup

```bash
conda env create -f environment.yml
```

## Usage

```bash
python sgt/pretrain.py
python sgt/mb_train.py     # Matbench
python sgt/hoip_train.py   # hybrid organic-inorganic perovskites
```

Input is a CSV with material id, composition, space-group symbol, lattice parameters and target values, as the README tabulates.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Set your data and pretrained-model paths in `config.yaml` before running.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/hongshuh/MatInFormer#readme) if it differs. Skill source: [`skills/matinformer/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/matinformer/SKILL.md).
