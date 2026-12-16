---
name: gamd
description: "Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training. Use when the user wants a learned graph-network force model for MD. Wraps the published tool at https://github.com/BaratiLab/GAMD."
metadata:
  group: "Simulation"
  order: 21
  tagline: "Learned graph-network force model for molecular dynamics"
  venue: "arXiv:2112.03383"
---

# gamd

Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training.

## Source

- Code: <https://github.com/BaratiLab/GAMD>
- License: MIT
- Pinned commit: `7de91526f1c8c06ea005920e6a55c3cf031c26b2` on `main`
- Paper: [Li, Meidani, Yadav, Barati Farimani, arXiv:2112.03383](https://arxiv.org/abs/2112.03383)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants a learned graph-network force model for MD.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Make my water simulations run faster using a learned model of the forces."
- "Train a graph-network force model that accelerates molecular dynamics for Lennard-Jones particles."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 42 MB of files) into `~/.cache/materials-skills/gamd` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. With `--with-data` it also downloads the datasets (about 1.1 GB): the Lennard-Jones data (132 MB); the TIP3P water data (401 MB); the TIP4P-Ew water data (484 MB); the processed DFT data (35 MB). Source: Google Drive (link in the README).

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

Needs an NVIDIA GPU: the README lists CuPy, which runs on CUDA. Not tested.

## Setup

PyTorch 1.7.1, jax-md, jax and jaxlib 0.1.67, PyTorch Lightning 1.3.0, DGL 0.7.0, CuPy 9.1.0, OpenMM and OpenMMTools.

## Usage

```bash
cd dataset
python generate_lj_data.py
```

The generated data and processed DFT data can be downloaded from the links in the README. Training commands follow in the README.

## Smallest run

**Light check, not the tool's main run.** Data generation with classical MD. It does not train or run the graph-network model.

The README's data-generation example runs classical MD for Lennard-Jones particles:

```bash
cd dataset
python generate_lj_data.py
```

## Limitations

- Packages the code imports: joblib, matplotlib, numpy, scikit-learn. Some are used only by analysis or data scripts.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
