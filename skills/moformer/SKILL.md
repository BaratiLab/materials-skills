---
name: moformer
description: "Structure-agnostic transformer for metal-organic framework property prediction. It takes the MOFid text string as input, so no 3D structure is needed, and is pretrained with a self-supervised framework. Use when the user wants to predict MOF properties from MOFid strings. Wraps the published tool at https://github.com/zcao0420/MOFormer."
metadata:
  group: "Porous materials"
  order: 11
  tagline: "MOF property prediction from MOFid strings, without a 3D structure"
  venue: "JACS 2023"
---

# moformer

Structure-agnostic transformer for metal-organic framework property prediction. It takes the MOFid text string as input, so no 3D structure is needed, and is pretrained with a self-supervised framework.

## Source

- Code: <https://github.com/zcao0420/MOFormer>
- License: Apache-2.0
- Pinned commit: `6a853cd44f05eb3ca117dd1d5069a83d21618339` on `main`
- Paper: [Cao, Magar, Wang, Barati Farimani, JACS 145, 2958 (2023)](https://doi.org/10.1021/jacs.2c11420)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants to predict MOF properties from MOFid strings.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Can I train a model on text strings of framework building blocks to predict surface area?"
- "Predict gas uptake for my MOFs from their MOFid strings."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 526 MB of files) into `~/.cache/materials-skills/moformer` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The README's install commands select CUDA builds, so expect to need Linux or Windows with an NVIDIA GPU. Not tested.

## Setup

```bash
conda create -n myenv python=3.9
conda install pytorch==1.10.1 cudatoolkit=11.3 -c pytorch -c conda-forge
conda install --channel conda-forge pymatgen
pip install transformers
conda install -c conda-forge tensorboard
```

## Usage

```bash
python pretrain_SSL.py          # self-supervised pretraining
python finetune_transformer.py   # fine-tuning; config_ft_transformer.yaml
```

Benchmark datasets are in `benchmark_datasets/` and a pre-trained model is in `ckpt/`.

To predict the property for new MOFid strings, run this skill's script in the same environment, with the config and checkpoint from fine-tuning. The input CSV has a header row and the MOFid in the first column:

```bash
python <this skill's folder>/scripts/predict.py --repo . --config config_ft_transformer.yaml --checkpoint <fine-tuned model.pth> --input mofids.csv --out predictions.csv
```

## Smallest run

**Light check, not the tool's main run.** A demonstration notebook. It illustrates fine-tuning and is not the pretraining or benchmark runs that the usage commands above perform.

The README provides a notebook, `demo.ipynb`, for fine-tuning and supervised training. The repository includes the benchmark datasets in `benchmark_datasets` and pretrained checkpoints in `ckpt`.

## Limitations

- Packages the code imports: matplotlib, numpy, pandas, scikit-learn, tqdm. Some are used only by analysis or data scripts.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
