---
name: matinformer
description: Transformer language model for interpretable materials property prediction that tokenises crystal structure information including space-group symmetry. Use when the user wants a pretrained language model on crystals with interpretable attention. This skill points to the published tool at https://github.com/hongshuh/MatInFormer; it does not reimplement it.
---

# matinformer

Transformer language model for interpretable materials property prediction that tokenises crystal structure information including space-group symmetry.

## Source

- Code: <https://github.com/hongshuh/MatInFormer>
- Paper: [Huang, Magar, Xu, Barati Farimani, arXiv:2308.16259](https://arxiv.org/abs/2308.16259)

## When to use

Use this when the user wants a pretrained language model on crystals with interpretable attention.

## Setup (from the repository README)

```bash
conda env create -f environment.yml
```

## Run

```bash
cd /path/to/matinformer/
python sgt/pretrain.py
python sgt/mb_train.py     # Matbench
python sgt/hoip_train.py   # hybrid organic-inorganic perovskites
```

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
