---
name: meltpoolnet
description: "Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning. Use when the user wants melt pool predictions or the curated melt pool datasets. Wraps the published tool at https://github.com/BaratiLab/MeltpoolNet."
metadata:
  group: "Alloys and additive manufacturing"
  order: 17
  tagline: "Melt pool prediction models and datasets for metal additive manufacturing"
  venue: "Additive Manufacturing 2022"
---

# meltpoolnet

Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning.

## Source

- Code: <https://github.com/BaratiLab/MeltpoolNet>
- Pinned commit: `6d68e2acaad8d074134a7f3d843278649774d661` on `main`
- Paper: [Akbari et al., Additive Manufacturing 55, 102817 (2022)](https://doi.org/10.1016/j.addma.2022.102817)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants melt pool predictions or the curated melt pool datasets.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Which laser settings avoid keyholing in my powder-bed prints? There is published data."
- "I need melt pool geometry predictions for laser powder bed fusion, or the curated melt pool datasets."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 52 MB of files) into `~/.cache/materials-skills/meltpoolnet` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Setup

Use Python 3.7 (3.7.1 or newer).

```bash
conda create -n meltpoolnet python=3.7
conda activate meltpoolnet
pip install -r requirements.txt
```
Requires numpy, pandas, sklearn, XGBoost, matplotlib, scipy and hyperopt.

Data: `Data/meltpoolnet_regression.csv` (melt pool geometry) and `Data/meltpoolnet_classification.csv` (modes and defects). Code is provided as notebooks.

## Smallest run

The README documents no run smaller than the usage commands above.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
