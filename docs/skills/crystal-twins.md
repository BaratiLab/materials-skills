---
title: crystal-twins
parent: Skills
nav_order: 5
---

# crystal-twins

Self-supervised learning framework for crystals based on the Barlow Twins loss and a SimSiamese network, with a pretrained CGCNN tested on Matbench and Materials Project data.

| Field | Value |
|---|---|
| Code | [RishikeshMagar/Crystal-Twins](https://github.com/RishikeshMagar/Crystal-Twins) |
| Pinned commit | `6971ab5d9166` on `main` |
| License | MIT |
| Paper | [Magar, Wang, Barati Farimani, Crystal Twins: self-supervised learning for crystalline material property prediction, npj Comput. Mater. (2022)](https://doi.org/10.1038/s41524-022-00921-5) |
| Group | Crystals and molecules |
| README read | 2026-12-08 |

## When to use

Use this when the user has few labelled crystals and wants a pretrained crystal graph encoder.

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages. 

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/crystal-twins`; set `MATERIALS_SKILLS_HOME` to use another folder.

## Setup

Requires PyTorch, scikit-learn, pymatgen and ase (per the README).

## Usage

```bash
python contrast.py          # pretraining; parameters in config.yaml
python finetune_cgcnn.py     # fine-tuning on your data
python finetune_matbench.py  # fine-tuning on Matbench
```

For your own dataset the README requires an `id_prop.csv` in the dataset folder.

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/RishikeshMagar/Crystal-Twins#readme) if it differs. Skill source: [`skills/crystal-twins/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/crystal-twins/SKILL.md).
