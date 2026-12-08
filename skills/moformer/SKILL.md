---
name: moformer
description: Self-supervised transformer for metal-organic framework property prediction from MOFid strings. Use when the user wants to predict MOF properties and has structures or MOFid strings. This skill points to the published tool at https://github.com/zcao0420/MOFormer; it does not reimplement it.
---

# moformer

Self-supervised transformer for metal-organic framework property prediction from MOFid strings.

## Source

- Code: <https://github.com/zcao0420/MOFormer>
- Licence: Apache-2.0
- Paper: [Cao, Magar, Wang, Barati Farimani, JACS 145, 2958 (2023)](https://doi.org/10.1021/jacs.2c11420)

## When to use

Use this when the user wants to predict MOF properties and has structures or MOFid strings.

## Setup (from the repository README)

```bash
conda create -n myenv python=3.9
conda install pytorch==1.10.1 cudatoolkit=11.3 -c pytorch -c conda-forge
conda install --channel conda-forge pymatgen
pip install transformers
conda install -c conda-forge tensorboard
git clone https://github.com/zcao0420/MOFormer
```

## Run

```bash
python pretrain_SSL.py          # self-supervised pretraining
python finetune_transformer.py   # fine-tuning; config_ft_transformer.yaml
```

Benchmark datasets are in `benchmark_datasets/` and a pre-trained model is in `ckpt/`.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
