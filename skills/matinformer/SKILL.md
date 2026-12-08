---
name: matinformer
description: Language model for interpretable materials property prediction that learns the grammar of crystallography by tokenising space-group information. Use when the user wants a pretrained language model on crystals with interpretable attention. Wraps the published tool at https://github.com/hongshuh/MatInFormer.
---

# matinformer

Language model for interpretable materials property prediction that learns the grammar of crystallography by tokenising space-group information.

## Source

- Code: <https://github.com/hongshuh/MatInFormer>
- Paper: [Huang, Magar, Xu, Barati Farimani, arXiv:2308.16259](https://arxiv.org/abs/2308.16259)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants a pretrained language model on crystals with interpretable attention.

## Setup

```bash
conda env create -f environment.yml
```

## Usage

```bash
cd /path/to/matinformer/
python sgt/pretrain.py
python sgt/mb_train.py     # Matbench
python sgt/hoip_train.py   # hybrid organic-inorganic perovskites
```

Input is a CSV with material id, composition, space-group symbol, lattice parameters and target values, as the README tabulates.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
