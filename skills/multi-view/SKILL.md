---
name: multi-view
description: "Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts. Use when the user wants the multimodal text and graph adsorption-energy model. Wraps the published tool at https://github.com/hoon-ock/multi-view."
metadata:
  group: "Catalysis"
  order: 4
  tagline: "Multimodal (text and graph) adsorption-energy prediction"
  venue: "arXiv:2401.07408"
---

# multi-view

Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts.

## Source

- Code: <https://github.com/hoon-ock/multi-view>
- Pinned commit: `8a74f97266058823fc5939d6cd0d1709ee6b6085` on `main`
- Paper: [Ock, Badrinarayanan, Magar, Antony, Barati Farimani, arXiv:2401.07408](https://arxiv.org/abs/2401.07408)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants the multimodal text and graph adsorption-energy model.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Combine text and structure representations to rank adsorption energies without relaxing anything."
- "Use the model that aligns text descriptions of adsorbate-catalyst systems with graph embeddings to regress adsorption energy."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 3 MB of files) into `~/.cache/materials-skills/multi-view` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. With `--with-data` it also downloads the datasets (about 9.4 GB): oc20_cif_train.pkl.gz (299 MB); oc20dense_full.pkl (7 MB); oc20dense_cif_train.pkl.gz (14 MB); oc20_cif_val.pkl.gz (223 MB); checkpoint.zip (3037 MB); oc20dense_test_gnoc.pkl (2 MB); and 8 more files. Source: figshare (doi 10.6084/m9.figshare.27208356.v2).

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Setup

Python 3.8 recommended (3.6 or above) with `torch==2.5.1`, `transformers==4.47.1`, `tokenizers==0.21.0`, `pandas==2.2.3`, `pydantic==2.10.3`, `tqdm` and `wandb`. Download the data (Equiformer embeddings and CatBERTa text strings) and checkpoints from the figshare link in the README, then set the paths in the YAML files. Preprocessing steps are in `data/README.md`.

## Usage

```bash
python clip_run.py          # multimodal pretraining; clip_train.yml
python regress_run.py        # text-only regression fine-tuning; regress_train.yml
python regress_predict.py --data_path <PATH_TO_DATA> --pt_ckpt_dir_path <PATH_TO_CHECKPOINT> --save_path <PATH_TO_SAVE_PREDICTIONS>
```

Analysis scripts in `analysis/`: `parity_plot.py`, `get_section_attention.py`, `get_text_embedding.py`.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Set the data and checkpoint paths in the YAML files before running.
- Packages the code imports: matplotlib, numpy, ocpmodels, periodictable, rdkit, scipy, seaborn, scikit-learn. Some are used only by analysis or data scripts.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
