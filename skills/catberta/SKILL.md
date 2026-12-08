---
name: catberta
description: Predict adsorption energy from a text description of the adsorbate-catalyst system with a RoBERTa encoder, without a relaxation. Use when the user has OC20-style adsorbate/slab entries and wants a fast adsorption-energy estimate or the text embedding. This skill points to the published tool at https://github.com/hoon-ock/CatBERTa; it does not reimplement it.
---

# catberta

Predict adsorption energy from a text description of the adsorbate-catalyst system with a RoBERTa encoder, without a relaxation.

## Source

- Code: <https://github.com/hoon-ock/CatBERTa>
- Paper: [Ock, Guntuboina, Barati Farimani, ACS Catal. 13, 16032 (2023)](https://doi.org/10.1021/acscatal.3c04956)

## When to use

Use this when the user has OC20-style adsorbate/slab entries and wants a fast adsorption-energy estimate or the text embedding.

## Setup (from the repository README)

Python 3.8, PyTorch 1.11, transformers 4.29 (see the README for the full list).

## Run

```bash
python catberta_prediction.py --target energy --base --ckpt_dir "Path/to/checkpoint" --data_path "Path/to/data"
python catberta_prediction.py --target embed --base --ckpt_dir "Path/to/checkpoint" --data_path "Path/to/data"
```

`--target energy` predicts adsorption energy; `--target embed` returns the embedding. Fine-tuning: `python finetune_regression.py`, configured in `config/ft_config.yaml`.

## Caveats

- The README says checkpoints are available on request; they are not in the repository.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
