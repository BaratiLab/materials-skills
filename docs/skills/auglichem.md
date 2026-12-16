---
title: auglichem
parent: Skills
nav_order: 5
---

# auglichem

Augmentation library for crystalline and molecular systems. It also downloads the authors' benchmark datasets and provides model implementations.

| Field | Value |
|---|---|
| Code | [BaratiLab/AugLiChem](https://github.com/BaratiLab/AugLiChem) |
| Pinned commit | `d122d36a69f7` on `main` |
| License | MIT |
| Paper | [Magar et al., Mach. Learn.: Sci. Technol. 3, 045015 (2022)](https://doi.org/10.1088/2632-2153/ac9c84) |
| Group | Crystals and molecules |
| README read | 2026-12-08 |

## When to use

Use this when the user trains a crystal or molecule property model and wants augmentations that come from the published library.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Flip, rotate or perturb crystal graphs to expand a small training set."
- "Add augmentations to my crystal property model's training data using a published augmentation library."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 1 MB of files) into `~/.cache/materials-skills/auglichem` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The README gives install notes for Linux and for macOS on Apple silicon, and says the latter is harder. Not tested.

## Setup

```bash
pip install auglichem
```
Needs PyTorch and torch_geometric installed first.

Usage and the augmentation list are in the library documentation: https://baratilab.github.io/AugLiChem

## Smallest run

**Light check, not the tool's main run.** Tutorial notebooks for the library. They illustrate its use and are not a full training run.

The README points to example notebooks in the `examples/` directory for both the molecular and the crystal side of the package. They are downloaded separately and need `jupyter`.

## Limitations

- The README notes that macOS ARM64 is not officially supported.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/BaratiLab/AugLiChem#readme) if it differs. Skill source: [`skills/auglichem/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/auglichem/SKILL.md).
