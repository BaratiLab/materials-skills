---
name: alloybert
description: Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. The repository includes the MPEA (Young's modulus) and RAYS (refractory yield strength) datasets. Use when the user wants alloy property predictions from text descriptions. Wraps the published tool at https://github.com/cakshat/AlloyBERT.
---

# alloybert

Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. The repository includes the MPEA (Young's modulus) and RAYS (refractory yield strength) datasets.

## Source

- Code: <https://github.com/cakshat/AlloyBERT>
- License: MIT
- Paper: [AlloyBERT: alloy property prediction with large language models, Comput. Mater. Sci. (2024)](https://doi.org/10.1016/j.commatsci.2024.113256)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants alloy property predictions from text descriptions.

## Setup

```bash
git clone https://github.com/cakshat/AlloyBERT.git
cd AlloyBERT
```

## Usage

```bash
python main.py
```

Settings are in `config.yaml`. Data: `data/MPEA/MPEA.csv` and `data/ys_clean/ys_clean.csv`.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
