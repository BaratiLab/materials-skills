---
name: alloybert
description: Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. The repository includes the MPEA (Young's modulus) and RAYS (refractory yield strength) datasets. Use when the user wants alloy property predictions from text descriptions. This skill points to the published tool at https://github.com/cakshat/AlloyBERT; it does not reimplement it.
---

# alloybert

Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. The repository includes the MPEA (Young's modulus) and RAYS (refractory yield strength) datasets.

## Source

- Code: <https://github.com/cakshat/AlloyBERT>
- Licence: MIT
- Paper: [AlloyBERT: alloy property prediction with large language models](https://github.com/cakshat/AlloyBERT)

## When to use

Use this when the user wants alloy property predictions from text descriptions.

## Setup (from the repository README)

```bash
git clone https://github.com/cakshat/AlloyBERT.git
cd AlloyBERT
```

## Run

```bash
python main.py
```

Settings are in `config.yaml`. Data: `data/MPEA/MPEA.csv` and `data/ys_clean/ys_clean.csv`.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
