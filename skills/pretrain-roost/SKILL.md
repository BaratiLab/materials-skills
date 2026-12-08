---
name: pretrain-roost
description: Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs. Use when the user wants a pretrained composition model (no structure needed). This skill points to the published tool at https://github.com/hongshuh/PretrainRoost; it does not reimplement it.
---

# pretrain-roost

Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs.

## Source

- Code: <https://github.com/hongshuh/PretrainRoost>
- Licence: MIT
- Paper: [Pretraining on Roost, from the same group as MatInFormer; the README names no paper](https://github.com/hongshuh/PretrainRoost)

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

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
