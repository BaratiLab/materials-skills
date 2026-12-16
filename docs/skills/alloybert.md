---
title: alloybert
parent: Skills
nav_order: 16
---

# alloybert

Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. The repository includes the MPEA (Young's modulus) and RAYS (refractory yield strength) datasets.

| Field | Value |
|---|---|
| Code | [cakshat/AlloyBERT](https://github.com/cakshat/AlloyBERT) |
| Pinned commit | `7b84d77e5ea6` on `main` |
| License | MIT |
| Paper | [AlloyBERT: alloy property prediction with large language models, Comput. Mater. Sci. (2024)](https://doi.org/10.1016/j.commatsci.2024.113256) |
| Group | Alloys and additive manufacturing |
| README read | 2026-12-08 |

## When to use

Use this when the user wants alloy property predictions from text descriptions.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Teach a model to guess steel hardness from a sentence describing its recipe."
- "Predict the Young's modulus of a multi-principal-element alloy from a text description of its composition."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 3 MB of files) into `~/.cache/materials-skills/alloybert` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Setup

Install from the `requirements.txt` at the repository root, and set the training parameters in `config.yaml`.

## Usage

```bash
python main.py
```

Settings are in `config.yaml`. Data: `data/MPEA/MPEA.csv` and `data/ys_clean/ys_clean.csv`.

## Smallest run

The README documents no run smaller than the usage commands above.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/cakshat/AlloyBERT#readme) if it differs. Skill source: [`skills/alloybert/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/alloybert/SKILL.md).
