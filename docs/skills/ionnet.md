---
title: ionnet
parent: Skills
nav_order: 25
---

# ionnet

Neural network that predicts ion concentration profiles under nanoconfinement.

| Field | Value |
|---|---|
| Code | [zcao0420/IonNet](https://github.com/zcao0420/IonNet) |
| Pinned commit | `d11e0d5e037a` on `main` |
| Paper | [Cao, Wang, Lorsung, Barati Farimani, arXiv:2304.04896](https://arxiv.org/abs/2304.04896) |
| Group | Nanoconfinement |
| README read | 2026-12-08 |

## When to use

Use this when the user wants predicted ion concentration profiles under nanoconfinement.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "We want to know how salty water behaves squeezed into 1 nm slits. Which ions pile up near the walls?"
- "Predict ion concentration profiles under nanoconfinement."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 784 MB of files) into `~/.cache/materials-skills/ionnet` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The environment file is an export from Linux, so expect `conda env create` to work only on Linux. Not tested.

## Setup

```bash
conda env create -f ionnet.yaml
conda activate ionnet
```
Then install PyTorch for your platform.

See the repository for the model and data.

## Smallest run

The README documents no run smaller than the usage commands above.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/zcao0420/IonNet#readme) if it differs. Skill source: [`skills/ionnet/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/ionnet/SKILL.md).
