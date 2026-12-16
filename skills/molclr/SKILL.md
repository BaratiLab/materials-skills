---
name: molclr
description: "Molecular contrastive learning of representations with graph neural networks: pretraining on unlabeled molecules and fine-tuning on property data. Use when the user wants a pretrained molecular graph encoder. Wraps the published tool at https://github.com/yuyangw/MolCLR."
metadata:
  group: "Crystals and molecules"
  order: 9
  tagline: "Pretrained molecular graph encoder"
  venue: "Nat. Mach. Intell. 2022"
---

# molclr

Molecular contrastive learning of representations with graph neural networks: pretraining on unlabeled molecules and fine-tuning on property data.

## Source

- Code: <https://github.com/yuyangw/MolCLR>
- License: MIT
- Pinned commit: `3d3bc1912be27b0c97435fd9134f4d4c73d4c5ab` on `master`
- Paper: [Wang, Wang, Cao, Barati Farimani, Nat. Mach. Intell. (2022)](https://doi.org/10.1038/s42256-022-00447-x)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants a pretrained molecular graph encoder.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "My small-molecule dataset has few labels. How do I get a better starting point for a graph network?"
- "Pretrain a graph encoder on unlabeled molecules with contrastive learning, then fine-tune on a property."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 15 MB of files) into `~/.cache/materials-skills/molclr` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. With `--with-data` it also downloads the datasets (about 134 MB): the pre-training data and benchmarks (unzipped under `data/`, as the README says) (134 MB). Source: Google Drive (link in the README).

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The README's install commands select CUDA builds, so expect to need Linux or Windows with an NVIDIA GPU. Not tested.

## Setup

```bash
conda create --name molclr python=3.7
conda activate molclr
pip install torch==1.7.1+cu110 torchvision==0.8.2+cu110 -f https://download.pytorch.org/whl/torch_stable.html
pip install torch-geometric==1.6.3 torch-sparse==0.6.9 torch-scatter==2.0.6 -f https://pytorch-geometric.com/whl/torch-1.7.0+cu110.html
pip install PyYAML
conda install -c conda-forge rdkit=2020.09.1.0
conda install -c conda-forge tensorboard
```

## Usage

```bash
python molclr.py      # pretraining; config.yaml
python finetune.py     # fine-tuning; config_finetune.yaml
```

A pretrained checkpoint is in `ckpt/`.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Packages the code imports: networkx, numpy, pandas, scikit-learn. Some are used only by analysis or data scripts.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
