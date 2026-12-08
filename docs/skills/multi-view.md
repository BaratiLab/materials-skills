---
title: multi-view
parent: Skills
nav_order: 21
---

# multi-view

Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts.

| Field | Value |
|---|---|
| Code | [hoon-ock/multi-view](https://github.com/hoon-ock/multi-view) |
| Pinned commit | `8a74f9726605` on `main` |
| Paper | [Ock, Badrinarayanan, Magar, Antony, Barati Farimani, arXiv:2401.07408](https://arxiv.org/abs/2401.07408) |
| Group | Catalysis |
| README read | 2026-12-08 |

## When to use

Use this when the user wants the multimodal text and graph adsorption-energy model.

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages.

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/multi-view`; set `MATERIALS_SKILLS_HOME` to use another folder.

## Also needed

The script does not fetch these:

- The data and checkpoints are on [figshare](https://doi.org/10.6084/m9.figshare.27208356.v2) and are not downloaded by the script. The record lists several large files (a 3.0 GB `checkpoint.zip`, a 2.4 GB `ckpt.pt` and datasets of up to 3 GB each). Download what your task needs, place it as the README describes and update the paths in the YAML files.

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

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/hoon-ock/multi-view#readme) if it differs. Skill source: [`skills/multi-view/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/multi-view/SKILL.md).
