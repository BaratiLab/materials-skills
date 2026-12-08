---
title: alloybert
parent: Skills
nav_order: 12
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

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages. 

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/alloybert`; set `MATERIALS_SKILLS_HOME` to use another folder.

## Setup

```bash
git clone https://github.com/cakshat/AlloyBERT.git
cd AlloyBERT
```

## Usage

```bash
python main.py
```

Settings are in `config.yaml`. Data: `data/MPEA/MPEA.csv` and `data/ys_clean/ys_clean.csv`.

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/cakshat/AlloyBERT#readme) if it differs. Skill source: [`skills/alloybert/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/alloybert/SKILL.md).
