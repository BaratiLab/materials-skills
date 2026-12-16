---
name: auglichem
description: "Augmentation library for crystalline and molecular systems. It also downloads the authors' benchmark datasets and provides model implementations. Use when the user trains a crystal or molecule property model and wants augmentations that come from the published library. Wraps the published tool at https://github.com/BaratiLab/AugLiChem."
metadata:
  group: "Crystals and molecules"
  order: 5
  tagline: "Augmentation library for crystals and molecules, with benchmark datasets"
  venue: "Mach. Learn.: Sci. Technol. 2022"
---

# auglichem

Augmentation library for crystalline and molecular systems. It also downloads the authors' benchmark datasets and provides model implementations.

## Source

- Code: <https://github.com/BaratiLab/AugLiChem>
- License: MIT
- Pinned commit: `d122d36a69f7fc2e99f32aef26e065533abd3f09` on `main`
- Paper: [Magar et al., Mach. Learn.: Sci. Technol. 3, 045015 (2022)](https://doi.org/10.1088/2632-2153/ac9c84)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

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

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
