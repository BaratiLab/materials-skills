---
name: ionnet
description: Neural network that predicts ion concentration profiles under nanoconfinement. Use when the user wants predicted ion concentration profiles under nanoconfinement. Wraps the published tool at https://github.com/zcao0420/IonNet.
---

# ionnet

Neural network that predicts ion concentration profiles under nanoconfinement.

## Source

- Code: <https://github.com/zcao0420/IonNet>
- Paper: [Cao, Wang, Lorsung, Barati Farimani, arXiv:2304.04896](https://arxiv.org/abs/2304.04896)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants predicted ion concentration profiles under nanoconfinement.

## Setup

```bash
conda env create -f ionnet.yaml
conda activate ionnet
```
Then install PyTorch for your platform.

The README is short; see the repository for the model and data.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
