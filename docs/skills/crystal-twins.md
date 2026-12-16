---
title: crystal-twins
parent: Skills
nav_order: 6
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

Use this when the user has few labeled crystals and wants a pretrained crystal graph encoder.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "I need a self-supervised representation for materials with only a few hundred labeled structures."
- "I have only a few hundred labeled crystals. Give me a pretrained crystal graph encoder to fine-tune."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 213 MB of files) into `~/.cache/materials-skills/crystal-twins` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Setup

Requires PyTorch, scikit-learn, pymatgen and ase (per the README).

## Usage

```bash
python contrast.py          # pretraining; parameters in config.yaml
python finetune_cgcnn.py     # fine-tuning on your data
python finetune_matbench.py  # fine-tuning on Matbench
```

For your own dataset the README requires an `id_prop.csv` in the dataset folder.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Packages the code imports: numpy, pandas, torch-geometric, torch-scatter. Some are used only by analysis or data scripts.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/RishikeshMagar/Crystal-Twins#readme) if it differs. Skill source: [`skills/crystal-twins/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/crystal-twins/SKILL.md).
