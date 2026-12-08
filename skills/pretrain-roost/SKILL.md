---
name: pretrain-roost
description: Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs. Use when the user wants a pretrained composition model (no structure needed). Wraps the published tool at https://github.com/hongshuh/PretrainRoost.
---

# pretrain-roost

Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs.

## Source

- Code: <https://github.com/hongshuh/PretrainRoost>
- Licence: MIT
- Paper: [Huang, Magar, Barati Farimani, Pretraining strategies for structure agnostic material property prediction, J. Chem. Inf. Model. (2024)](https://doi.org/10.1021/acs.jcim.3c00919)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants a pretrained composition model (no structure needed).

## Setup

```bash
conda env create -f environment.yml
```

## Usage

```bash
cd /path/to/pretrain_roost/
python roost-pretrain_config_ssl.py
```

Configs are `config.yaml` and `config_ssl.yaml`; element embeddings are in `el-embeddings`.

## Limitations

- The README does not cite a paper. The link above is matched by repository owner, authors and topic (composition-only, structure-agnostic pretraining), not stated by the authors; confirm with them before citing it as the source of this code.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
