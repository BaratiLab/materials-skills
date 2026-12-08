---
name: mofgpt
description: Pipeline that fine-tunes a generative model on MOF data, generates candidates, trains a reinforcement-learning stage towards a property target, and analyses the outputs against the training data. Use when the user wants to generate MOFs with a targeted property. This skill points to the published tool at https://github.com/srivathsanb14/MOFGPT; it does not reimplement it.
---

# mofgpt

Pipeline that fine-tunes a generative model on MOF data, generates candidates, trains a reinforcement-learning stage towards a property target, and analyses the outputs against the training data.

## Source

- Code: <https://github.com/srivathsanb14/MOFGPT>
- Paper: [MOFGPT: metal-organic framework generation with reinforcement learning](https://github.com/srivathsanb14/MOFGPT)

## When to use

Use this when the user wants to generate MOFs with a targeted property.

## Setup (from the repository README)

```bash
conda create -n mofgpt python=3.8
conda activate mofgpt
pip install -r requirements.txt
pip install huggingface_hub
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='srivathsanb14/MOFGPT', local_dir='./saved_models/MOFGPT')"
```

## Run

```bash
python run_full_pipeline.py --dataset-folders <dataset folders> --finetune-config ./config/config_finetune.yaml --rl-config ./config/rl/config.yaml --targets mean mean_plus_1std mean_plus_2std --num-generations 100 --continue-on-failure
```

Dataset analysis for setting RL targets: `python data_analysis.py --config config/rl/config.yaml --property-col 1 --property-name "CH4 adsorption" --output-dir ./analysis --target-types mean mean_plus_1std mean_plus_2std --optimization-mode higher`.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
