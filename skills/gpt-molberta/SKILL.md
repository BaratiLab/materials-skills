---
name: gpt-molberta
description: "Text-based molecular property prediction: molecules are described in text (atom types, elemental properties) instead of SMILES, and BERT and RoBERTa models are compared on MoleculeNet regression tasks. Use when the user wants language-model property prediction for molecules from text descriptions. Wraps the published tool at https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa."
metadata:
  group: "Crystals and molecules"
  order: 10
  tagline: "Molecular property prediction from text descriptions"
  venue: "arXiv:2310.03030"
---

# gpt-molberta

Text-based molecular property prediction: molecules are described in text (atom types, elemental properties) instead of SMILES, and BERT and RoBERTa models are compared on MoleculeNet regression tasks.

## Source

- Code: <https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa>
- License: MIT
- Pinned commit: `12908fe87d879f7e85d08d8a5b8aa6dd49fea704` on `main`
- Paper: [GPT-MolBERTa: GPT molecular features language model for molecular property prediction, arXiv (2023)](https://doi.org/10.48550/arxiv.2310.03030)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants language-model property prediction for molecules from text descriptions.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Turn molecules into short written descriptions and let a language model predict solubility."
- "Predict molecular properties from text descriptions of the molecules instead of SMILES."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 1 MB of files) into `~/.cache/materials-skills/gpt-molberta` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. By default it also downloads the pretrained RoBERTa model (328 MB, Google Drive (link in the README)); the pretrained BERT model (328 MB, Google Drive (link in the README)). Add `--no-weights` to skip. With `--with-data` it also downloads the datasets (about 100 MB): the text-description datasets (unzipped in the repository root, as the README says) (100 MB). Source: Google Drive (link in the README).

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Also needed

The script does not fetch these. You provide them:

- An OpenAI account and a GPT API key saved as a text file in the repository folder, as the README describes (used to generate descriptions).

## Setup

Python 3.10.1 with openai 0.27.6, backoff 2.2.1, tokenizers 0.11.4, transformers 4.28.0 and rdkit 2023.3.2, as the README lists them. An OpenAI account and a GPT API key, saved as a text file in the repository folder, are needed to generate descriptions.

## Usage

```bash
python tokenization.py
python pretraining.py
```

Configs: `config_pretrain.yaml`, `config_finetune.yaml`. The text-based MoleculeNet datasets are in `datasets/`; the fine-tuning script is `finetune.py`.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Packages the code imports: numpy, pandas, scikit-learn, torch, tqdm. Some are used only by analysis or data scripts.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
