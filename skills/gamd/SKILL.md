---
name: gamd
description: Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training. Use when the user wants a learned graph-network force model for MD. Wraps the published tool at https://github.com/BaratiLab/GAMD.
---

# gamd

Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training.

## Source

- Code: <https://github.com/BaratiLab/GAMD>
- License: MIT
- Pinned commit: `7de91526f1c8c06ea005920e6a55c3cf031c26b2` on `main`
- Paper: [Li, Meidani, Yadav, Barati Farimani, arXiv:2112.03383](https://arxiv.org/abs/2112.03383)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants a learned graph-network force model for MD.

## Get the tool

Run the script in this skill's folder. It clones the authors' repository (about 42 MB of files) into `~/.cache/materials-skills/gamd` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages.

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Also needed

The script does not fetch these:

- Pretrained checkpoints are in the repository (`code/`). The generated and processed training data are on Google Drive and Zenodo; the links are in the README.

## Setup

PyTorch 1.7.1, jax-md, jax and jaxlib 0.1.67, PyTorch Lightning 1.3.0, DGL 0.7.0, CuPy 9.1.0, OpenMM and OpenMMTools.

## Usage

```bash
cd dataset
python generate_lj_data.py
```

The generated data and processed DFT data can be downloaded from the links in the README. Training commands follow in the README.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
