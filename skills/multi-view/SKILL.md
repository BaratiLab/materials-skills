---
name: multi-view
description: Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts. Use when the user wants the multimodal text and graph adsorption-energy model. This skill points to the published tool at https://github.com/hoon-ock/multi-view; it does not reimplement it.
---

# multi-view

Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts.

## Source

- Code: <https://github.com/hoon-ock/multi-view>
- Paper: [Ock, Badrinarayanan, Magar, Antony, Barati Farimani, arXiv:2401.07408](https://arxiv.org/abs/2401.07408)

## When to use

Use this when the user wants the multimodal text and graph adsorption-energy model.

## Setup (from the repository README)

The README's prerequisites section is marked as under construction. The training data (Equiformer embeddings and CatBERTa text strings) and checkpoints are linked from the README.

## Run

```bash
python clip_run.py          # multimodal pretraining; clip_train.yml
python regress_run.py        # text-only regression fine-tuning; regress_train.yml
python regress_predict.py --data_path <PATH_TO_DATA> --pt_ckpt_dir_path <PATH_TO_CHECKPOINT> --save_path <PATH_TO_SAVE_PREDICTIONS>
```

Analysis scripts in `analysis/`: `parity_plot.py`, `get_section_attention.py`, `get_text_embedding.py`.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
