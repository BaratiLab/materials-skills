---
title: moformer
parent: Skills
nav_order: 7
---

# moformer

Structure-agnostic transformer for metal-organic framework property prediction. It takes the MOFid text string as input, so no 3D structure is needed, and is pretrained with a self-supervised framework.

| Field | Value |
|---|---|
| Code | [zcao0420/MOFormer](https://github.com/zcao0420/MOFormer) |
| Pinned commit | `6a853cd44f05` on `main` |
| License | Apache-2.0 |
| Paper | [Cao, Magar, Wang, Barati Farimani, JACS 145, 2958 (2023)](https://doi.org/10.1021/jacs.2c11420) |
| Group | Porous materials |
| README read | 2026-12-08 |

## When to use

Use this when the user wants to predict MOF properties from MOFid strings.

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages. 

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/moformer`; set `MATERIALS_SKILLS_HOME` to use another folder.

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

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/zcao0420/MOFormer#readme) if it differs. Skill source: [`skills/moformer/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/moformer/SKILL.md).
