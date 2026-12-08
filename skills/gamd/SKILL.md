---
name: gamd
description: Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training. Use when the user wants a learned graph-network force model for MD. This skill points to the published tool at https://github.com/BaratiLab/GAMD; it does not reimplement it.
---

# gamd

Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training.

## Source

- Code: <https://github.com/BaratiLab/GAMD>
- Licence: MIT
- Paper: [Li, Meidani, Yadav, Barati Farimani, arXiv:2112.03383](https://arxiv.org/abs/2112.03383)

## When to use

Use this when the user wants a learned graph-network force model for MD.

## Setup (from the repository README)

PyTorch 1.7.1, jax-md, jax and jaxlib 0.1.67, PyTorch Lightning 1.3.0, DGL 0.7.0, CuPy 9.1.0, OpenMM and OpenMMTools.

## Run

```bash
cd dataset
python generate_lj_data.py
```

The generated data and processed DFT data can be downloaded from the links in the README. Training commands follow in the README.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
