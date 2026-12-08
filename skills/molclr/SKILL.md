---
name: molclr
description: Molecular contrastive learning of representations with graph neural networks: pretraining on unlabelled molecules and fine-tuning on property data. Use when the user wants a pretrained molecular graph encoder. This skill points to the published tool at https://github.com/yuyangw/MolCLR; it does not reimplement it.
---

# molclr

Molecular contrastive learning of representations with graph neural networks: pretraining on unlabelled molecules and fine-tuning on property data.

## Source

- Code: <https://github.com/yuyangw/MolCLR>
- Licence: MIT
- Paper: [Wang, Wang, Cao, Barati Farimani, Nat. Mach. Intell. (2022)](https://doi.org/10.1038/s42256-022-00447-x)

## When to use

Use this when the user wants a pretrained molecular graph encoder.

## Setup (from the repository README)

```bash
conda create --name molclr python=3.7
conda activate molclr
pip install torch==1.7.1+cu110 torchvision==0.8.2+cu110 -f https://download.pytorch.org/whl/torch_stable.html
pip install torch-geometric==1.6.3 torch-sparse==0.6.9 torch-scatter==2.0.6 -f https://pytorch-geometric.com/whl/torch-1.7.0+cu110.html
pip install PyYAML
conda install -c conda-forge rdkit=2020.09.1.0
conda install -c conda-forge tensorboard
git clone https://github.com/yuyangw/MolCLR.git
```

## Run

```bash
python molclr.py      # pretraining; config.yaml
python finetune.py     # fine-tuning; config_finetune.yaml
```

A pretrained checkpoint is in `ckpt/`.

## Caveats

- Molecules rather than crystals.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
