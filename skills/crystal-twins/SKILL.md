---
name: crystal-twins
description: Self-supervised learning framework for crystals based on the Barlow Twins loss and a SimSiamese network, with a pretrained CGCNN tested on Matbench and Materials Project data. Use when the user has few labelled crystals and wants a pretrained crystal graph encoder. This skill points to the published tool at https://github.com/RishikeshMagar/Crystal-Twins; it does not reimplement it.
---

# crystal-twins

Self-supervised learning framework for crystals based on the Barlow Twins loss and a SimSiamese network, with a pretrained CGCNN tested on Matbench and Materials Project data.

## Source

- Code: <https://github.com/RishikeshMagar/Crystal-Twins>
- Licence: MIT
- Paper: [Magar, Wang, Barati Farimani, Crystal Twins: self-supervised learning for crystalline material property prediction](https://github.com/RishikeshMagar/Crystal-Twins)

## When to use

Use this when the user has few labelled crystals and wants a pretrained crystal graph encoder.

## Setup (from the repository README)

Requires PyTorch, scikit-learn, pymatgen and ase (per the README).

## Run

```bash
python contrast.py          # pretraining; parameters in config.yaml
python finetune_cgcnn.py     # fine-tuning on your data
python finetune_matbench.py  # fine-tuning on Matbench
```

For your own dataset the README requires an `id_prop.csv` in the dataset folder.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
