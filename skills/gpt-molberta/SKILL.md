---
name: gpt-molberta
description: Text-based molecular property prediction: molecules are described in text (atom types, elemental properties) instead of SMILES, and BERT and RoBERTa models are compared on MoleculeNet regression tasks. Use when the user wants language-model property prediction for molecules from text descriptions. Wraps the published tool at https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa.
---

# gpt-molberta

Text-based molecular property prediction: molecules are described in text (atom types, elemental properties) instead of SMILES, and BERT and RoBERTa models are compared on MoleculeNet regression tasks.

## Source

- Code: <https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa>
- License: MIT
- Pinned commit: `12908fe87d879f7e85d08d8a5b8aa6dd49fea704` on `main`
- Paper: [GPT-MolBERTa: GPT molecular features language model for molecular property prediction, arXiv (2023)](https://doi.org/10.48550/arxiv.2310.03030)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants language-model property prediction for molecules from text descriptions.

## Get the tool

Run the script in this skill's folder. It clones the authors' repository (about 1 MB of files) into `~/.cache/materials-skills/gpt-molberta` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages.

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Also needed

The script does not fetch these:

- The pretrained RoBERTa and BERT models and the datasets are on Google Drive; the links are in the README. Descriptions are generated with an OpenAI account and a GPT API key saved as a text file, as the README describes.

## Setup

```bash
git clone https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa.git
cd GPT-MolBERTa
```

## Usage

```bash
python tokenization.py
python pretraining.py
```

Configs: `config_pretrain.yaml`, `config_finetune.yaml`. The text-based MoleculeNet datasets are in `datasets/`; the fine-tuning script is `finetune.py`.

## Limitations

- Molecules rather than crystals.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
