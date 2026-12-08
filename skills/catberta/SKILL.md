---
name: catberta
description: Predicts adsorption energy from textual descriptions of adsorbate-catalyst systems with a pre-trained RoBERTa encoder. Text is generated from the Open Catalyst Project dataset. Use when the user wants adsorption-energy predictions or text embeddings for OC20-style adsorbate-catalyst entries. Wraps the published tool at https://github.com/hoon-ock/CatBERTa.
---

# catberta

Predicts adsorption energy from textual descriptions of adsorbate-catalyst systems with a pre-trained RoBERTa encoder. Text is generated from the Open Catalyst Project dataset.

## Source

- Code: <https://github.com/hoon-ock/CatBERTa>
- Paper: [Ock, Guntuboina, Barati Farimani, ACS Catal. 13, 16032 (2023)](https://doi.org/10.1021/acscatal.3c04956)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants adsorption-energy predictions or text embeddings for OC20-style adsorbate-catalyst entries.

## Setup

Python 3.8, PyTorch 1.11, transformers 4.29 (see the README for the full list).

## Usage

```bash
python catberta_prediction.py --target energy --base --ckpt_dir "Path/to/checkpoint" --data_path "Path/to/data"
python catberta_prediction.py --target embed --base --ckpt_dir "Path/to/checkpoint" --data_path "Path/to/data"
```

`--target energy` predicts adsorption energy; `--target embed` returns the embedding. Fine-tuning: `python finetune_regression.py`, configured in `config/ft_config.yaml`.

## Limitations

- The README says checkpoints are available on request; they are not in the repository.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
