---
name: distmlip
description: Library for graph-parallel multi-GPU inference with machine-learned interatomic potentials: CHGNet and TensorNet (MatGL), MACE and UMA (fairchem). It wraps the original model packages, so their features carry over. Use when the user needs MLIP simulation on a system too large for one GPU. This skill points to the published tool at https://github.com/AegisIK/DistMLIP; it does not reimplement it.
---

# distmlip

Library for graph-parallel multi-GPU inference with machine-learned interatomic potentials: CHGNet and TensorNet (MatGL), MACE and UMA (fairchem). It wraps the original model packages, so their features carry over.

## Source

- Code: <https://github.com/AegisIK/DistMLIP>
- Licence: Apache-2.0
- Paper: [Han, Deng, Barati Farimani, Ceder, arXiv:2506.02023](https://arxiv.org/abs/2506.02023)

## When to use

Use this when the user needs MLIP simulation on a system too large for one GPU.

## Setup (from the repository README)

Install PyTorch, then DGL for MatGL models, then from source:
```bash
git clone git@github.com:AegisIK/DistMLIP.git
cd DistMLIP
pip install -e .[matgl]    # CHGNet, TensorNet
pip install -e .[mace]     # MACE
pip install -e .[fairchem] # UMA
python setup.py build_ext --inplace
```
Install only one extra.

Load an existing model with `from_existing` as the README describes. The README recommends fine-tuning in the original library first.

## Caveats

- Single-node multi-GPU only; the README lists multi-machine inference as future work. The pip release was still `TODO` in the README.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
