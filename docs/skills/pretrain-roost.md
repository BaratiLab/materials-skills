---
title: pretrain-roost
parent: Skills
nav_order: 8
---

# pretrain-roost

Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs.

| Field | Value |
|---|---|
| Code | [hongshuh/PretrainRoost](https://github.com/hongshuh/PretrainRoost) |
| Pinned commit | `07b4581a2e56` on `main` |
| License | MIT |
| Paper | [Huang, Magar, Barati Farimani, Pretraining strategies for structure agnostic material property prediction, J. Chem. Inf. Model. (2024)](https://doi.org/10.1021/acs.jcim.3c00919) |
| Group | Crystals and molecules |
| README read | 2026-12-08 |

## When to use

Use this when the user wants a pretrained composition model (no structure needed).

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "I have a spreadsheet of 400 perovskite formulas and measured band gaps, no crystal files. What can I train?"
- "Pretrain a composition-only model with self-supervision; I have no structures, just formulas."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 97 MB of files) into `~/.cache/materials-skills/pretrain-roost` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The environment file is an export from Linux, so expect `conda env create` to work only on Linux. Not tested.

## Setup

Take `scikit-learn` 1.0.1 from conda, in a copy of the environment file:

```bash
awk '{print} /^dependencies:/{print "  - scikit-learn=1.0.1"}' environment.yml > environment.adjusted.yml
conda env create -n pretrain-roost -f environment.adjusted.yml
```

On Linux with glibc 2.41 or newer, also clear the executable-stack flag on the PyTorch libraries, with `patchelf` from an environment of its own:

```bash
conda create -n patchelf -c conda-forge "patchelf>=0.18"
conda activate pretrain-roost
conda run -n patchelf patchelf --clear-execstack "$CONDA_PREFIX"/lib/python3.10/site-packages/torch/lib/*.so*
```

## Usage

```bash
python roost-pretrain_config_ssl.py
```

Configs are `config.yaml` and `config_ssl.yaml`; element embeddings are in `el-embeddings`.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- The paper link above is matched by repository owner, authors and topic; confirm it before citing it as the source of this code.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/hongshuh/PretrainRoost#readme) if it differs. Skill source: [`skills/pretrain-roost/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/pretrain-roost/SKILL.md).
