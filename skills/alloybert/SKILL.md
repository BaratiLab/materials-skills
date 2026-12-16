---
name: alloybert
description: "Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. The repository includes the MPEA (Young's modulus) and RAYS (refractory yield strength) datasets. Use when the user wants alloy property predictions from text descriptions. Wraps the published tool at https://github.com/cakshat/AlloyBERT."
metadata:
  group: "Alloys and additive manufacturing"
  order: 16
  tagline: "Alloy property prediction from text descriptions"
  venue: "Comput. Mater. Sci. 2024"
---

# alloybert

Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. The repository includes the MPEA (Young's modulus) and RAYS (refractory yield strength) datasets.

## Source

- Code: <https://github.com/cakshat/AlloyBERT>
- License: MIT
- Pinned commit: `7b84d77e5ea630313ce8558070d703a98c8604d6` on `main`
- Paper: [AlloyBERT: alloy property prediction with large language models, Comput. Mater. Sci. (2024)](https://doi.org/10.1016/j.commatsci.2024.113256)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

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

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
