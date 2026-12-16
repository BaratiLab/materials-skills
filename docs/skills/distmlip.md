---
title: distmlip
parent: Skills
nav_order: 23
---

# distmlip

Library for graph-parallel multi-GPU inference with machine-learned interatomic potentials: CHGNet and TensorNet (MatGL), MACE and UMA (fairchem). It wraps the original model packages, so their features carry over.

| Field | Value |
|---|---|
| Code | [AegisIK/DistMLIP](https://github.com/AegisIK/DistMLIP) |
| Pinned commit | `9824cd4350f4` on `main` |
| License | Apache-2.0 |
| Paper | [Han, Deng, Barati Farimani, Ceder, arXiv:2506.02023](https://arxiv.org/abs/2506.02023) |
| Group | Simulation |
| README read | 2026-12-08 |

## When to use

Use this when the user needs MLIP simulation on a system too large for one GPU.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "My GNN potential works on 5k atoms but runs out of memory at 500k. What are my options?"
- "My MLIP simulation is too big for one GPU. Distribute inference across several GPUs."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 0 MB of files) into `~/.cache/materials-skills/distmlip` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

A multi-GPU inference library, so its purpose needs GPUs. Not tested.

## Setup

Install PyTorch, then DGL for MatGL models, then from source:
```bash
pip install -e .[matgl]    # CHGNet, TensorNet
pip install -e .[mace]     # MACE
pip install -e .[fairchem] # UMA
pip install "setuptools<81" # UMA only
python setup.py build_ext --inplace
```
Install only one extra.

Load an existing model with `from_existing` as the README describes. The README recommends fine-tuning in the original library first.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Single-node multi-GPU only; the README lists multi-machine inference as future work.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/AegisIK/DistMLIP#readme) if it differs. Skill source: [`skills/distmlip/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/distmlip/SKILL.md).
