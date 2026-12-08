---
title: gamd
parent: Skills
nav_order: 16
---

# gamd

Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training.

| Field | Value |
|---|---|
| Code | [BaratiLab/GAMD](https://github.com/BaratiLab/GAMD) |
| Pinned commit | `7de91526f1c8` on `main` |
| License | MIT |
| Paper | [Li, Meidani, Yadav, Barati Farimani, arXiv:2112.03383](https://arxiv.org/abs/2112.03383) |
| Group | Simulation |
| README read | 2026-12-08 |

## When to use

Use this when the user wants a learned graph-network force model for MD.

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages. With `--with-data` it also downloads the datasets (about 1.1 GB): the Lennard-Jones data (132 MB); the TIP3P water data (401 MB); the TIP4P-Ew water data (484 MB); the processed DFT data (35 MB). Source: Google Drive (link in the README).

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/gamd`; set `MATERIALS_SKILLS_HOME` to use another folder.

## Setup

PyTorch 1.7.1, jax-md, jax and jaxlib 0.1.67, PyTorch Lightning 1.3.0, DGL 0.7.0, CuPy 9.1.0, OpenMM and OpenMMTools.

## Usage

```bash
cd dataset
python generate_lj_data.py
```

The generated data and processed DFT data can be downloaded from the links in the README. Training commands follow in the README.

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/BaratiLab/GAMD#readme) if it differs. Skill source: [`skills/gamd/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/gamd/SKILL.md).
