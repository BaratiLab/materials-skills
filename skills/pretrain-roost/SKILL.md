---
name: pretrain-roost
description: "Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs. Use when the user wants a pretrained composition model (no structure needed). Wraps the published tool at https://github.com/hongshuh/PretrainRoost."
metadata:
  group: "Crystals and molecules"
  order: 8
  tagline: "Self-supervised pretraining for the composition-based Roost model"
  venue: "J. Chem. Inf. Model. 2024 (matched)"
---

# pretrain-roost

Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs.

## Source

- Code: <https://github.com/hongshuh/PretrainRoost>
- License: MIT
- Pinned commit: `07b4581a2e56d8a8fff807b9ea97689afd3ee522` on `main`
- Paper: [Huang, Magar, Barati Farimani, Pretraining strategies for structure agnostic material property prediction, J. Chem. Inf. Model. (2024)](https://doi.org/10.1021/acs.jcim.3c00919)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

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

## Setup

```bash
conda env create -f environment.yml
```

## Usage

```bash
python roost-pretrain_config_ssl.py
```

Configs are `config.yaml` and `config_ssl.yaml`; element embeddings are in `el-embeddings`.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- The README does not cite a paper. The link above is matched by repository owner, authors and topic (composition-only, structure-agnostic pretraining), not stated by the authors; confirm with them before citing it as the source of this code.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README; the README takes precedence over this page.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
