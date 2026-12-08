---
title: catberta
parent: Skills
nav_order: 1
---

# catberta

Predicts adsorption energy from textual descriptions of adsorbate-catalyst systems with a pre-trained RoBERTa encoder. Text is generated from the Open Catalyst Project dataset.

| Field | Value |
|---|---|
| Code | [hoon-ock/CatBERTa](https://github.com/hoon-ock/CatBERTa) |
| Pinned commit | `efc3c93ca83b` on `main` |
| Paper | [Ock, Guntuboina, Barati Farimani, ACS Catal. 13, 16032 (2023)](https://doi.org/10.1021/acscatal.3c04956) |
| Group | Catalysis |
| README read | 2026-12-08 |

## When to use

Use this when the user wants adsorption-energy predictions or text embeddings for OC20-style adsorbate-catalyst entries.

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages. 

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/catberta`; set `MATERIALS_SKILLS_HOME` to use another folder.

## Also needed

The script does not fetch these. You provide them:

- Checkpoints: the README says to ask the authors for them.
- Full dataset: a [Google Drive folder](https://drive.google.com/drive/folders/1puiJ9FbLEA3QIHmZromecEndlemag9hg?usp=sharing), which cannot be fetched with a plain download; a sample is in `data/`.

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

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/hoon-ock/CatBERTa#readme) if it differs. Skill source: [`skills/catberta/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/catberta/SKILL.md).
