---
title: ionnet
parent: Skills
nav_order: 19
---

# ionnet

Neural network that predicts ion concentration profiles under nanoconfinement.

| Field | Value |
|---|---|
| Code | [zcao0420/IonNet](https://github.com/zcao0420/IonNet) |
| Pinned commit | `d11e0d5e037a` on `main` |
| Paper | [Cao, Wang, Lorsung, Barati Farimani, arXiv:2304.04896](https://arxiv.org/abs/2304.04896) |
| Group | Nanoconfinement and membranes |
| README read | 2026-12-08 |

## When to use

Use this when the user wants predicted ion concentration profiles under nanoconfinement.

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages. 

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/ionnet`; set `MATERIALS_SKILLS_HOME` to use another folder.

## Setup

```bash
conda env create -f ionnet.yaml
conda activate ionnet
```
Then install PyTorch for your platform.

The README is short; see the repository for the model and data.

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/zcao0420/IonNet#readme) if it differs. Skill source: [`skills/ionnet/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/ionnet/SKILL.md).
