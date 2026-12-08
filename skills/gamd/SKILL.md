---
name: gamd
description: Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training. Use when the user wants a learned graph-network force model for MD. Wraps the published tool at https://github.com/BaratiLab/GAMD.
---

# gamd

Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training.

## Source

- Code: <https://github.com/BaratiLab/GAMD>
- Licence: MIT
- Paper: [Li, Meidani, Yadav, Barati Farimani, arXiv:2112.03383](https://arxiv.org/abs/2112.03383)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants a learned graph-network force model for MD.

## Setup

PyTorch 1.7.1, jax-md, jax and jaxlib 0.1.67, PyTorch Lightning 1.3.0, DGL 0.7.0, CuPy 9.1.0, OpenMM and OpenMMTools.

## Usage

```bash
cd dataset
python generate_lj_data.py
```

The generated data and processed DFT data can be downloaded from the links in the README. Training commands follow in the README.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
