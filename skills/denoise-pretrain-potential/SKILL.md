---
name: denoise-pretrain-potential
description: "Denoise pretraining of invariant and equivariant GNN potentials on non-equilibrium molecules, then fine-tuning for potential prediction (ANI-1, ANI-1x, ISO17, MD22, SPICE). Use when the user wants a pretrained neural potential or wants to pretrain one with limited labels. Wraps the published tool at https://github.com/yuyangw/Denoise-Pretrain-ML-Potential."
metadata:
  group: "Simulation"
  order: 22
  tagline: "Denoise pretraining of GNN potentials for molecules"
  venue: "J. Chem. Theory Comput. 2023"
---

# denoise-pretrain-potential

Denoise pretraining of invariant and equivariant GNN potentials on non-equilibrium molecules, then fine-tuning for potential prediction (ANI-1, ANI-1x, ISO17, MD22, SPICE).

## Source

- Code: <https://github.com/yuyangw/Denoise-Pretrain-ML-Potential>
- License: MIT
- Pinned commit: `2c46c295414a49124c58218a9a44f78e232d1fff` on `master`
- Paper: [Wang, Xu, Li, Barati Farimani, J. Chem. Theory Comput. (2023)](https://doi.org/10.1021/acs.jctc.3c00289)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants a pretrained neural potential or wants to pretrain one with limited labels.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "I have a few DFT labels for organic molecules and want a neural force field without starting from scratch."
- "Pretrain a neural interatomic potential with denoising when I have few DFT labels."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 37 MB of files) into `~/.cache/materials-skills/denoise-pretrain-potential` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The README's install commands select CUDA builds, so expect to need Linux or Windows with an NVIDIA GPU. Not tested.

## Also needed

The script does not fetch these. You provide them:

- Fine-tuning datasets (ANI-1, ANI-1x, SPICE and others) from the links in the README. They are large and task-specific, so the script does not fetch them.

## Setup

```bash
conda create --name ml_potential python=3.8
conda activate ml_potential
conda install pytorch==1.12.0 cudatoolkit=11.6 -c pytorch -c conda-forge
conda install pyg -c pyg
conda install -c dglteam/label/cu116 dgl
conda install -c conda-forge tensorboard openmm
pip install PyYAML rdkit ase
pip install git+https://github.com/AMLab-Amsterdam/lie_learn
```

## Usage

```bash
python pretrain.py   # config_pretrain.yaml
python train.py      # fine-tuning
```

Pre-trained `model.pth` checkpoints and configs are in the `ckpt` folder.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Packages the code imports: e3nn, h5py, matplotlib, numpy, packaging, scipy, scikit-learn, torch-cluster, torch-scatter. Some are used only by analysis or data scripts.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
