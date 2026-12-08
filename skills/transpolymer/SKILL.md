---
name: transpolymer
description: RoBERTa-style transformer pretrained on polymer SMILES, fine-tuned for polymer property prediction. Use when the user wants polymer property predictions from SMILES with a published pretrained model. Wraps the published tool at https://github.com/ChangwenXu98/TransPolymer.
---

# transpolymer

RoBERTa-style transformer pretrained on polymer SMILES, fine-tuned for polymer property prediction.

## Source

- Code: <https://github.com/ChangwenXu98/TransPolymer>
- License: MIT
- Paper: [Xu, Wang, Barati Farimani, npj Comput. Mater. 9, 64 (2023)](https://arxiv.org/abs/2209.01307)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants polymer property predictions from SMILES with a published pretrained model.

## Setup

```bash
conda create --name TransPolymer python=3.9
conda activate TransPolymer
conda install pytorch==1.12.0 torchvision torchaudio cudatoolkit=11.3 -c pytorch
pip install transformers==4.20.1
pip install PyYAML==6.0
pip install fairscale==0.4.6
conda install -c conda-forge rdkit=2022.3.4
git clone https://github.com/ChangwenXu98/TransPolymer.git
```
The README also pins scikit-learn, tensorboard, torchmetrics, packaging, seaborn and opentsne.

Pretraining and fine-tuning commands and the config files are in the README.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
