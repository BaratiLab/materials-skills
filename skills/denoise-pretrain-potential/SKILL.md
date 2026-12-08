---
name: denoise-pretrain-potential
description: Denoise pretraining of invariant and equivariant GNN potentials on non-equilibrium molecules, then fine-tuning for potential prediction (ANI-1, ANI-1x, ISO17, MD22, SPICE). Use when the user wants a pretrained neural potential or wants to pretrain one with limited labels. This skill points to the published tool at https://github.com/yuyangw/Denoise-Pretrain-ML-Potential; it does not reimplement it.
---

# denoise-pretrain-potential

Denoise pretraining of invariant and equivariant GNN potentials on non-equilibrium molecules, then fine-tuning for potential prediction (ANI-1, ANI-1x, ISO17, MD22, SPICE).

## Source

- Code: <https://github.com/yuyangw/Denoise-Pretrain-ML-Potential>
- Licence: MIT
- Paper: [Wang, Xu, Li, Barati Farimani, J. Chem. Theory Comput. (2023)](https://doi.org/10.1021/acs.jctc.3c00289)

## When to use

Use this when the user wants a pretrained neural potential or wants to pretrain one with limited labels.

## Setup (from the repository README)

```bash
conda create --name ml_potential python=3.8
conda activate ml_potential
conda install pytorch==1.12.0 cudatoolkit=11.6 -c pytorch -c conda-forge
conda install pyg -c pyg
conda install -c dglteam/label/cu116 dgl
conda install -c conda-forge tensorboard openmm
pip install PyYAML rdkit ase
pip install git+https://github.com/AMLab-Amsterdam/lie_learn
git clone https://github.com/yuyangw/Denoise-Pretrain-ML-Potential.git
```

## Run

```bash
python pretrain.py   # config_pretrain.yaml
python train.py      # fine-tuning
```

Pre-trained `model.pth` checkpoints and configs are in the `ckpt` folder.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
