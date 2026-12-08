---
name: ionnet
description: Neural network that predicts ion concentration profiles in nanochannels from channel width, molarity and ion type. Use when the user wants ion concentration profiles under nanoconfinement without running MD. This skill points to the published tool at https://github.com/zcao0420/IonNet; it does not reimplement it.
---

# ionnet

Neural network that predicts ion concentration profiles in nanochannels from channel width, molarity and ion type.

## Source

- Code: <https://github.com/zcao0420/IonNet>
- Paper: [Cao, Wang, Lorsung, Barati Farimani, arXiv:2304.04896](https://arxiv.org/abs/2304.04896)

## When to use

Use this when the user wants ion concentration profiles under nanoconfinement without running MD.

## Setup (from the repository README)

```bash
conda env create -f ionnet.yaml
conda activate ionnet
```
Then install PyTorch for your platform.

The README is short; see the repository for the model and data.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
