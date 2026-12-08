---
name: distmlip
description: Library for graph-parallel multi-GPU inference with machine-learned interatomic potentials: CHGNet and TensorNet (MatGL), MACE and UMA (fairchem). It wraps the original model packages, so their features carry over. Use when the user needs MLIP simulation on a system too large for one GPU. Wraps the published tool at https://github.com/AegisIK/DistMLIP.
---

# distmlip

Library for graph-parallel multi-GPU inference with machine-learned interatomic potentials: CHGNet and TensorNet (MatGL), MACE and UMA (fairchem). It wraps the original model packages, so their features carry over.

## Source

- Code: <https://github.com/AegisIK/DistMLIP>
- Licence: Apache-2.0
- Paper: [Han, Deng, Barati Farimani, Ceder, arXiv:2506.02023](https://arxiv.org/abs/2506.02023)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user needs MLIP simulation on a system too large for one GPU.

## Setup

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

## Limitations

- Single-node multi-GPU only; the README lists multi-machine inference as future work. The pip release was still `TODO` in the README.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
