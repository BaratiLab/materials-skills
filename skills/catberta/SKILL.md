---
name: catberta
description: "Predicts adsorption energy from textual descriptions of adsorbate-catalyst systems with a pre-trained RoBERTa encoder. Text is generated from the Open Catalyst Project dataset. Use when the user wants adsorption-energy predictions or text embeddings for OC20-style adsorbate-catalyst entries. Wraps the published tool at https://github.com/hoon-ock/CatBERTa."
metadata:
  group: "Catalysis"
  order: 1
  tagline: "Adsorption-energy prediction from text descriptions of adsorbate-catalyst systems"
  venue: "ACS Catal. 2023"
---

# catberta

Predicts adsorption energy from textual descriptions of adsorbate-catalyst systems with a pre-trained RoBERTa encoder. Text is generated from the Open Catalyst Project dataset.

## Source

- Code: <https://github.com/hoon-ock/CatBERTa>
- Pinned commit: `efc3c93ca83bf8f23a784dea8aa9d186ab6360e7` on `main`
- Paper: [Ock, Guntuboina, Barati Farimani, ACS Catal. 13, 16032 (2023)](https://doi.org/10.1021/acscatal.3c04956)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants adsorption-energy predictions or text embeddings for OC20-style adsorbate-catalyst entries.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Describe each catalytic system in words and have a language model estimate how strongly the molecule sticks."
- "Predict the adsorption energy of *OH on a Cu(111) entry from the Open Catalyst text descriptions."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 15 MB of files) into `~/.cache/materials-skills/catberta` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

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

## Smallest run

**Light check, not the tool's main run.** A data sample that shows the input format. It is not a model run.

The repository's `data` folder holds a small subset of the training and validation data, which the README describes as an illustration of the format the model uses. The full dataset is linked in the README.

## Limitations

- Checkpoints are available from the authors on request.
- Packages the code imports: matplotlib, numpy, pandas, seaborn, scikit-learn, tqdm, wandb. Some are used only by analysis or data scripts.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
