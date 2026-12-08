---
name: moformer
description: Structure-agnostic transformer for metal-organic framework property prediction. It takes the MOFid text string as input, so no 3D structure is needed, and is pretrained with a self-supervised framework. Use when the user wants to predict MOF properties from MOFid strings. Wraps the published tool at https://github.com/zcao0420/MOFormer.
---

# moformer

Structure-agnostic transformer for metal-organic framework property prediction. It takes the MOFid text string as input, so no 3D structure is needed, and is pretrained with a self-supervised framework.

## Source

- Code: <https://github.com/zcao0420/MOFormer>
- License: Apache-2.0
- Paper: [Cao, Magar, Wang, Barati Farimani, JACS 145, 2958 (2023)](https://doi.org/10.1021/jacs.2c11420)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants to predict MOF properties from MOFid strings.

## Setup

```bash
conda create -n myenv python=3.9
conda install pytorch==1.10.1 cudatoolkit=11.3 -c pytorch -c conda-forge
conda install --channel conda-forge pymatgen
pip install transformers
conda install -c conda-forge tensorboard
git clone https://github.com/zcao0420/MOFormer
```

## Usage

```bash
python pretrain_SSL.py          # self-supervised pretraining
python finetune_transformer.py   # fine-tuning; config_ft_transformer.yaml
```

Benchmark datasets are in `benchmark_datasets/` and a pre-trained model is in `ckpt/`.

## Limitations

- The README creates the environment as `myenv` but activates `moformer`; use one name for both.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
