---
name: pretrain-roost
description: Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs. Use when the user wants a pretrained composition model (no structure needed). This skill points to the published tool at https://github.com/hongshuh/PretrainRoost; it does not reimplement it.
---

# pretrain-roost

Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs.

## Source

- Code: <https://github.com/hongshuh/PretrainRoost>
- Licence: MIT
- Paper: [Huang, Magar, Barati Farimani, Pretraining strategies for structure agnostic material property prediction, J. Chem. Inf. Model. (2024)](https://doi.org/10.1021/acs.jcim.3c00919)

## When to use

Use this when the user wants a pretrained composition model (no structure needed).

## Setup (from the repository README)

```bash
conda env create -f environment.yml
```

## Run

```bash
cd /path/to/pretrain_roost/
python roost-pretrain_config_ssl.py
```

Configs are `config.yaml` and `config_ssl.yaml`; element embeddings are in `el-embeddings`.

## Caveats

- The README does not cite a paper. The link above is matched by repository owner, authors and topic (composition-only, structure-agnostic pretraining), not stated by the authors; confirm with them before citing it as the source of this code.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
