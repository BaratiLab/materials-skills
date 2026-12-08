---
name: crystal-twins
description: Self-supervised learning framework for crystals based on the Barlow Twins loss and a SimSiamese network, with a pretrained CGCNN tested on Matbench and Materials Project data. Use when the user has few labelled crystals and wants a pretrained crystal graph encoder. Wraps the published tool at https://github.com/RishikeshMagar/Crystal-Twins.
---

# crystal-twins

Self-supervised learning framework for crystals based on the Barlow Twins loss and a SimSiamese network, with a pretrained CGCNN tested on Matbench and Materials Project data.

## Source

- Code: <https://github.com/RishikeshMagar/Crystal-Twins>
- Licence: MIT
- Paper: [Magar, Wang, Barati Farimani, Crystal Twins: self-supervised learning for crystalline material property prediction, npj Comput. Mater. (2022)](https://doi.org/10.1038/s41524-022-00921-5)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user has few labelled crystals and wants a pretrained crystal graph encoder.

## Setup

Requires PyTorch, scikit-learn, pymatgen and ase (per the README).

## Usage

```bash
python contrast.py          # pretraining; parameters in config.yaml
python finetune_cgcnn.py     # fine-tuning on your data
python finetune_matbench.py  # fine-tuning on Matbench
```

For your own dataset the README requires an `id_prop.csv` in the dataset folder.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
