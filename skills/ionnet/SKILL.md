---
name: ionnet
description: "Neural network that predicts ion concentration profiles under nanoconfinement. Use when the user wants predicted ion concentration profiles under nanoconfinement. Wraps the published tool at https://github.com/zcao0420/IonNet."
metadata:
  group: "Nanoconfinement"
  order: 25
  tagline: "Ion concentration profiles under nanoconfinement"
  venue: "arXiv:2304.04896"
---

# ionnet

Neural network that predicts ion concentration profiles under nanoconfinement.

## Source

- Code: <https://github.com/zcao0420/IonNet>
- Pinned commit: `d11e0d5e037a517c8d664ce89ef43cead13e1c8b` on `main`
- Paper: [Cao, Wang, Lorsung, Barati Farimani, arXiv:2304.04896](https://arxiv.org/abs/2304.04896)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants predicted ion concentration profiles under nanoconfinement.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "We want to know how salty water behaves squeezed into 1 nm slits. Which ions pile up near the walls?"
- "Predict ion concentration profiles under nanoconfinement."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 784 MB of files) into `~/.cache/materials-skills/ionnet` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The environment file is an export from Linux, so expect `conda env create` to work only on Linux. Not tested.

## Setup

```bash
conda env create -f ionnet.yaml
conda activate ionnet
```
Then install PyTorch for your platform.

See the repository for the model and data.

## Smallest run

The README documents no run smaller than the usage commands above.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
