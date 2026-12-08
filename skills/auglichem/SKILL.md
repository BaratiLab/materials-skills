---
name: auglichem
description: Augmentation library for crystalline and molecular systems. It also downloads the authors' benchmark datasets and provides model implementations. Use when the user trains a crystal or molecule property model and wants augmentations that come from the published library. Wraps the published tool at https://github.com/BaratiLab/AugLiChem.
---

# auglichem

Augmentation library for crystalline and molecular systems. It also downloads the authors' benchmark datasets and provides model implementations.

## Source

- Code: <https://github.com/BaratiLab/AugLiChem>
- Licence: MIT
- Paper: [Magar et al., Mach. Learn.: Sci. Technol. 3, 045015 (2022)](https://doi.org/10.1088/2632-2153/ac9c84)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user trains a crystal or molecule property model and wants augmentations that come from the published library.

## Setup

```bash
pip install auglichem
```
Needs PyTorch and torch_geometric installed first.

Usage and the augmentation list are in the library documentation: https://baratilab.github.io/AugLiChem

## Limitations

- The README notes that macOS ARM64 is not officially supported.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
