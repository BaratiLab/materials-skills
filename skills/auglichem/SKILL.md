---
name: auglichem
description: Data augmentation library for crystals and molecules, for graph-based property models. Use when the user trains a crystal or molecule property model and wants augmentations that come from the published library. This skill points to the published tool at https://github.com/BaratiLab/AugLiChem; it does not reimplement it.
---

# auglichem

Data augmentation library for crystals and molecules, for graph-based property models.

## Source

- Code: <https://github.com/BaratiLab/AugLiChem>
- Licence: MIT
- Paper: [Magar et al., Mach. Learn.: Sci. Technol. 3, 045015 (2022)](https://doi.org/10.1088/2632-2153/ac9c84)

## When to use

Use this when the user trains a crystal or molecule property model and wants augmentations that come from the published library.

## Setup (from the repository README)

```bash
pip install auglichem
```
Needs PyTorch and torch_geometric installed first.

Usage and the augmentation list are in the library documentation: https://baratilab.github.io/AugLiChem

## Caveats

- The README notes that macOS ARM64 is not officially supported.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
