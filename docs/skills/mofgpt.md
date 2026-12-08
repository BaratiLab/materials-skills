---
title: mofgpt
parent: Skills
nav_order: 8
---

# mofgpt

Pipeline that fine-tunes a generative model on MOF data, generates candidates, trains a reinforcement-learning stage towards a property target, and analyses the outputs against the training data.

| Field | Value |
|---|---|
| Code | [srivathsanb14/MOFGPT](https://github.com/srivathsanb14/MOFGPT) |
| Pinned commit | `1d2cf6080ca4` on `main` |
| Paper | [MOFGPT: generative design of metal-organic frameworks using language models, J. Chem. Inf. Model. (2025)](https://doi.org/10.1021/acs.jcim.5c01625) |
| Group | Porous materials |
| README read | 2026-12-08 |

## When to use

Use this when the user wants to generate MOFs with a targeted property.

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages. It also downloads the pretrained MOFGPT model (382 MB, from Hugging Face (srivathsanb14/MOFGPT, revision 1a6503d)). Add `--no-weights` to skip the download.

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/mofgpt`; set `MATERIALS_SKILLS_HOME` to use another folder.

## Setup

```bash
conda create -n mofgpt python=3.8
conda activate mofgpt
pip install -r requirements.txt
pip install huggingface_hub
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='srivathsanb14/MOFGPT', local_dir='./saved_models/MOFGPT')"
```

## Usage

```bash
python run_full_pipeline.py --dataset-folders <dataset folders> --finetune-config ./config/config_finetune.yaml --rl-config ./config/rl/config.yaml --targets mean mean_plus_1std mean_plus_2std --num-generations 100 --continue-on-failure
```

Dataset analysis for setting RL targets: `python data_analysis.py --config config/rl/config.yaml --property-col 1 --property-name "CH4 adsorption" --output-dir ./analysis --target-types mean mean_plus_1std mean_plus_2std --optimization-mode higher`.

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/srivathsanb14/MOFGPT#readme) if it differs. Skill source: [`skills/mofgpt/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/mofgpt/SKILL.md).
