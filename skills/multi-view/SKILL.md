---
name: multi-view
description: Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts. Use when the user wants the multimodal text and graph adsorption-energy model. Wraps the published tool at https://github.com/hoon-ock/multi-view.
---

# multi-view

Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts.

## Source

- Code: <https://github.com/hoon-ock/multi-view>
- Paper: [Ock, Badrinarayanan, Magar, Antony, Barati Farimani, arXiv:2401.07408](https://arxiv.org/abs/2401.07408)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants the multimodal text and graph adsorption-energy model.

## Setup

Python 3.8 recommended (3.6 or above) with `torch==2.5.1`, `transformers==4.47.1`, `tokenizers==0.21.0`, `pandas==2.2.3`, `pydantic==2.10.3`, `tqdm` and `wandb`. Download the data (Equiformer embeddings and CatBERTa text strings) and checkpoints from the figshare link in the README, then set the paths in the YAML files. Preprocessing steps are in `data/README.md`.

## Usage

```bash
python clip_run.py          # multimodal pretraining; clip_train.yml
python regress_run.py        # text-only regression fine-tuning; regress_train.yml
python regress_predict.py --data_path <PATH_TO_DATA> --pt_ckpt_dir_path <PATH_TO_CHECKPOINT> --save_path <PATH_TO_SAVE_PREDICTIONS>
```

Analysis scripts in `analysis/`: `parity_plot.py`, `get_section_attention.py`, `get_text_embedding.py`.

## Limitations

- The README marks its Prerequisites section as under construction; the package pins above are the ones it lists.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
