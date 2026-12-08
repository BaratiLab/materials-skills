---
name: gpt-molberta
description: Text-based molecular property prediction: molecules are described in text (atom types, elemental properties) instead of SMILES, and BERT and RoBERTa models are compared on MoleculeNet regression tasks. Use when the user wants language-model property prediction for molecules from text descriptions. This skill points to the published tool at https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa; it does not reimplement it.
---

# gpt-molberta

Text-based molecular property prediction: molecules are described in text (atom types, elemental properties) instead of SMILES, and BERT and RoBERTa models are compared on MoleculeNet regression tasks.

## Source

- Code: <https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa>
- Licence: MIT
- Paper: [GPT-MolBERTa: GPT molecular features language model for molecular property prediction](https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa)

## When to use

Use this when the user wants language-model property prediction for molecules from text descriptions.

## Setup (from the repository README)

```bash
git clone https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa.git
cd GPT-MolBERTa
```

## Run

```bash
python tokenization.py
python pretraining.py
```

Configs: `config_pretrain.yaml`, `config_finetune.yaml`. The text-based MoleculeNet datasets are in `datasets/`; the fine-tuning script is `finetune.py`.

## Caveats

- Molecules rather than crystals.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
