---
name: matinformer
description: "Language model for interpretable materials property prediction that learns the grammar of crystallography by tokenizing space-group information. Use when the user wants a pretrained language model on crystals with interpretable attention. Wraps the published tool at https://github.com/hongshuh/MatInFormer."
metadata:
  group: "Crystals and molecules"
  order: 7
  tagline: "Pretrained language model for crystals with interpretable attention"
  venue: "arXiv:2308.16259"
---

# matinformer

Language model for interpretable materials property prediction that learns the grammar of crystallography by tokenizing space-group information.

## Source

- Code: <https://github.com/hongshuh/MatInFormer>
- Pinned commit: `8c4a7f588b6c0482326f79648f22c2758ea7c838` on `master`
- Paper: [Huang, Magar, Xu, Barati Farimani, arXiv:2308.16259](https://arxiv.org/abs/2308.16259)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants a pretrained language model on crystals with interpretable attention.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Which space group explains why this model predicts a higher formation energy? I want attention maps."
- "Train a language model on crystals that tokenizes space-group information and shows interpretable attention."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 2 MB of files) into `~/.cache/materials-skills/matinformer` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The environment file is an export from Linux, so expect `conda env create` to work only on Linux. Not tested.

## Setup

```bash
conda env create -f environment.yml
```

## Usage

```bash
python sgt/pretrain.py
python sgt/mb_train.py     # Matbench
python sgt/hoip_train.py   # hybrid organic-inorganic perovskites
```

Input is a CSV with material id, composition, space-group symbol, lattice parameters and target values, as the README tabulates.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Set your data and pretrained-model paths in `config.yaml` before running.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
