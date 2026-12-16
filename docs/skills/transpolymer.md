---
title: transpolymer
parent: Skills
nav_order: 13
---

# transpolymer

RoBERTa-style transformer pretrained on polymer SMILES, fine-tuned for polymer property prediction.

| Field | Value |
|---|---|
| Code | [ChangwenXu98/TransPolymer](https://github.com/ChangwenXu98/TransPolymer) |
| Pinned commit | `8399d4816ce7` on `master` |
| License | MIT |
| Paper | [Xu, Wang, Barati Farimani, npj Comput. Mater. 9, 64 (2023)](https://arxiv.org/abs/2209.01307) |
| Group | Polymers |
| README read | 2026-12-08 |

## When to use

Use this when the user wants polymer property predictions from SMILES with a published pretrained model.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Given polymer repeat units as strings, estimate which ones are stiffest without running simulations."
- "Predict polymer properties from SMILES with a pretrained transformer."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 2 MB of files) into `~/.cache/materials-skills/transpolymer` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. The repository uses Git LFS, so `git-lfs` must be installed; the script pulls the model and data (about 330 MB for the pretrained model, plus the datasets).

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The README's install commands select CUDA builds, so expect to need Linux or Windows with an NVIDIA GPU. Not tested.

## Setup

```bash
conda create --name TransPolymer python=3.9
conda activate TransPolymer
conda install pytorch==1.12.0 torchvision torchaudio cudatoolkit=11.3 -c pytorch
pip install transformers==4.20.1
pip install PyYAML==6.0
pip install fairscale==0.4.6
conda install -c conda-forge rdkit=2022.3.4
```
The README also pins scikit-learn, tensorboard, torchmetrics, packaging, seaborn and opentsne.

Pretraining and fine-tuning commands and the config files are in the README.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Packages the code imports: matplotlib, numpy, pandas, regex, tqdm. Some are used only by analysis or data scripts.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/ChangwenXu98/TransPolymer#readme) if it differs. Skill source: [`skills/transpolymer/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/transpolymer/SKILL.md).
