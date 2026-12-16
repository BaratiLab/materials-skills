---
name: mofgpt
description: "Pipeline that fine-tunes a generative model on MOF data, generates candidates, trains a reinforcement-learning stage toward a property target, and analyses the outputs against the training data. Use when the user wants to generate MOFs with a targeted property. Wraps the published tool at https://github.com/srivathsanb14/MOFGPT."
metadata:
  group: "Porous materials"
  order: 12
  tagline: "Generative design of MOFs with targeted properties"
  venue: "J. Chem. Inf. Model. 2025"
---

# mofgpt

Pipeline that fine-tunes a generative model on MOF data, generates candidates, trains a reinforcement-learning stage toward a property target, and analyses the outputs against the training data.

## Source

- Code: <https://github.com/srivathsanb14/MOFGPT>
- Pinned commit: `1d2cf6080ca4a2b25d3bb6c862ccc4a457aa04bc` on `main`
- Paper: [MOFGPT: generative design of metal-organic frameworks using language models, J. Chem. Inf. Model. (2025)](https://doi.org/10.1021/acs.jcim.5c01625)
- README read: 2026-12-08. Commands below are adapted from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants to generate MOFs with a targeted property.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Our lab screens porous crystals for storing natural gas. Propose new candidates beyond the database."
- "Generate new MOFs that target high methane adsorption using reinforcement learning on a pretrained generative model."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 627 MB of files) into `~/.cache/materials-skills/mofgpt` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. By default it also downloads the pretrained MOFGPT model (382 MB, Hugging Face (srivathsanb14/MOFGPT, revision 1a6503d)). Add `--no-weights` to skip.

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Setup

Use Python 3.9:

```bash
conda create -n mofgpt python=3.9
conda activate mofgpt
pip install -r requirements.txt
pip install torchmetrics huggingface_hub
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='srivathsanb14/MOFGPT', local_dir='./saved_models/MOFGPT')"
```

## Usage

The scripts are in `models/` and are run from there; the paths in the authors' configs are relative to that folder.

```bash
cd models
python run_full_pipeline.py --dataset-folders ../benchmark_datasets/finetune/hMOF_CH4_0.5_small_mofid_finetune ../benchmark_datasets/finetune/hMOF_CH4_0.05_small_mofid_finetune --finetune-config ../config/config_finetune.yaml --rl-config ../config/rl/config.yaml --targets mean mean_plus_1std mean_plus_2std --num-generations 100 --continue-on-failure
```

Dataset analysis for setting RL targets: `python data_analysis.py --config ../config/rl/config.yaml --property-col 1 --property-name "CH4 adsorption" --output-dir ./analysis --target-types mean mean_plus_1std mean_plus_2std --optimization-mode higher`.

To get generated MOFs as MOFid strings in the format of the datasets, for example to pass them to the `moformer` skill, run this skill's script on the CSV written by `finetune_inference.py`. `--exclude` leaves out strings that are already in the given dataset files:

```bash
python <this skill's folder>/scripts/mofids.py <generated.csv> --repo .. --out mofids.csv --exclude <dataset folder>/train.csv <dataset folder>/val.csv <dataset folder>/test.csv
```

## Smallest run

**Light check, not the tool's main run.** A data analysis only. It does not fine-tune, generate MOFs or train the reinforcement-learning model, so it does not exercise the generative model.

The README's analysis step computes dataset statistics and the reinforcement-learning targets without training a model:

```bash
cd models
python data_analysis.py \
    --config ../config/rl/config.yaml \
    --property-col 1 \
    --property-name "CH4 adsorption" \
    --output-dir ./analysis \
    --target-types mean mean_plus_1std mean_plus_2std \
    --optimization-mode higher
```

## Limitations

- Fine-tuning, generation and the reinforcement-learning stage are training runs; plan for a GPU.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
