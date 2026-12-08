<p align="center"><img src="docs/img/banner.svg" alt="Materials Skills: 26 Agent Skills for published materials tools" width="100%"></p>

<p align="center"><a href="https://baratilab.github.io/materials-skills/video.html"><img src="docs/media/preview_full.gif" width="100%" alt="Overview video: a Monday-morning reading list, then a tour of the skills"></a></p>

<p align="center"><sub>Preview at 5x speed. <a href="https://baratilab.github.io/materials-skills/video.html">Watch the video (2:15)</a> or <a href="docs/media/ms_full.mp4">download the MP4</a>. A Monday-morning scenario, then a tour of the skills and the tool behind each.</sub></p>

<p align="center">
<a href="https://baratilab.github.io/materials-skills/">Documentation</a> &middot;
<a href="#install">Install</a> &middot;
<a href="#skills">Skills</a> &middot;
<a href="docs/video.md">Video</a> &middot;
<a href="https://baratilab.github.io/materials-skills/use-cases.html">Which skill do I need?</a> &middot;
<a href="CONTRIBUTING.md">Contributing</a>
</p>

# Materials Skills

Materials Skills is a set of 26 [Agent Skills](https://skills.sh) that guide an AI agent through installing and running tools published by the [Barati Farimani Lab](https://github.com/BaratiLab) at Carnegie Mellon University and its collaborators. Each skill names the tool's repository, paper and license, includes a script that downloads the tool at a pinned commit, and gives the setup and run steps from that repository's README.

## Install

```bash
# Install every skill
npx skills add BaratiLab/materials-skills --all

# Choose skills interactively
npx skills add BaratiLab/materials-skills

# Install one skill
npx skills add BaratiLab/materials-skills --skill transpolymer

# Install globally for Claude Code only
npx skills add BaratiLab/materials-skills --all -g -a claude-code

# List the skills without installing
npx skills add BaratiLab/materials-skills --list
```

## Using a skill

1. **Install** the skills you need (see above).
2. **Ask** for the task in plain language, for example: *"Set up TransPolymer and fine-tune it on my polymer CSV."*
3. **The agent** reads the matching skill and runs its `scripts/setup.sh`, which downloads the authors' repository at a pinned commit, along with the public model files its README points to. It then follows the tool's own setup and run steps from its README. If something cannot run in your environment (GPU, license, checkpoints), it is instructed to say so and give you the commands.
4. **You** check the tool's output against the paper and your own data before relying on it.

## Skills

### Catalysis

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`catberta`](skills/catberta/SKILL.md) | Adsorption-energy predictions from text descriptions of adsorbate-catalyst systems. | [hoon-ock/CatBERTa](https://github.com/hoon-ock/CatBERTa) | [link](https://doi.org/10.1021/acscatal.3c04956) |
| [`adsorb-agent`](skills/adsorb-agent/SKILL.md) | The most stable adsorption configuration of an adsorbate on a surface. | [hoon-ock/CatalystAIgent](https://github.com/hoon-ock/CatalystAIgent) | [link](https://doi.org/10.1039/d5dd00298b) |
| [`catalyst-agent`](skills/catalyst-agent/SKILL.md) | An agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction. | [BaratiLab/Catalyst_agent](https://github.com/BaratiLab/Catalyst_agent) | [link](https://arxiv.org/abs/2603.01311) |
| [`multi-view`](skills/multi-view/SKILL.md) | The multimodal text and graph adsorption-energy model. | [hoon-ock/multi-view](https://github.com/hoon-ock/multi-view) | [link](https://arxiv.org/abs/2401.07408) |

### Crystals and molecules

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`auglichem`](skills/auglichem/SKILL.md) | Augmentations for crystalline and molecular systems. | [BaratiLab/AugLiChem](https://github.com/BaratiLab/AugLiChem) | [link](https://doi.org/10.1088/2632-2153/ac9c84) |
| [`crystal-twins`](skills/crystal-twins/SKILL.md) | A self-supervised pretrained CGCNN for crystal property prediction. | [RishikeshMagar/Crystal-Twins](https://github.com/RishikeshMagar/Crystal-Twins) | [link](https://doi.org/10.1038/s41524-022-00921-5) |
| [`matinformer`](skills/matinformer/SKILL.md) | A pretrained language model on crystals with interpretable attention. | [hongshuh/MatInFormer](https://github.com/hongshuh/MatInFormer) | [link](https://arxiv.org/abs/2308.16259) |
| [`pretrain-roost`](skills/pretrain-roost/SKILL.md) | A pretrained composition model (no structure needed). | [hongshuh/PretrainRoost](https://github.com/hongshuh/PretrainRoost) | [link](https://doi.org/10.1021/acs.jcim.3c00919) |
| [`molclr`](skills/molclr/SKILL.md) | A pretrained molecular graph encoder. | [yuyangw/MolCLR](https://github.com/yuyangw/MolCLR) | [link](https://doi.org/10.1038/s42256-022-00447-x) |
| [`gpt-molberta`](skills/gpt-molberta/SKILL.md) | Language-model property prediction for molecules from text descriptions. | [Suryanarayanan-Balaji/GPT-MolBERTa](https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa) | [link](https://doi.org/10.48550/arxiv.2310.03030) |

### Porous materials

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`moformer`](skills/moformer/SKILL.md) | MOF property predictions from MOFid strings, without a 3D structure. | [zcao0420/MOFormer](https://github.com/zcao0420/MOFormer) | [link](https://doi.org/10.1021/jacs.2c11420) |
| [`mofgpt`](skills/mofgpt/SKILL.md) | Generate MOFs with a targeted property. | [srivathsanb14/MOFGPT](https://github.com/srivathsanb14/MOFGPT) | [link](https://doi.org/10.1021/acs.jcim.5c01625) |

### Polymers

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`transpolymer`](skills/transpolymer/SKILL.md) | Polymer property predictions from SMILES with a published pretrained model. | [ChangwenXu98/TransPolymer](https://github.com/ChangwenXu98/TransPolymer) | [link](https://arxiv.org/abs/2209.01307) |
| [`polymer-agent`](skills/polymer-agent/SKILL.md) | An agent that optimises polymers towards property targets. | [BaratiLab/Polymer-Agent](https://github.com/BaratiLab/Polymer-Agent) | [link](https://doi.org/10.1021/acs.jcim.6c00343) |
| [`polyjarvis`](skills/polyjarvis/SKILL.md) | Polymer density, Tg or bulk modulus from MD. | [arz-2/PolyJarvis](https://github.com/arz-2/PolyJarvis) | [link](https://arxiv.org/abs/2604.02537) |

### Alloys and additive manufacturing

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`alloybert`](skills/alloybert/SKILL.md) | Alloy property predictions from text descriptions. | [cakshat/AlloyBERT](https://github.com/cakshat/AlloyBERT) | [link](https://doi.org/10.1016/j.commatsci.2024.113256) |
| [`meltpoolnet`](skills/meltpoolnet/SKILL.md) | Melt pool predictions or the curated melt pool datasets. | [BaratiLab/MeltpoolNet](https://github.com/BaratiLab/MeltpoolNet) | [link](https://doi.org/10.1016/j.addma.2022.102817) |
| [`alloy-evaluation-agents`](skills/alloy-evaluation-agents/SKILL.md) | An agent workflow for alloy evaluation (requires Thermo-Calc). | [BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) | [link](https://doi.org/10.1016/j.addlet.2026.100355) |

### Data and literature

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`material-database-agent`](skills/material-database-agent/SKILL.md) | Build a materials dataset from papers. | [BaratiLab/Material-Database-Agent](https://github.com/BaratiLab/Material-Database-Agent) | [link](https://doi.org/10.48550/arxiv.2605.04278) |
| [`matsci-llm-agents`](skills/matsci-llm-agents/SKILL.md) | An LLM agent that coordinates materials databases and simulation tools. | [cakshat/MatSci-LLM-Agents](https://github.com/cakshat/MatSci-LLM-Agents) | [link](https://doi.org/10.1038/s43246-025-00994-x) |

### Simulation

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`gamd`](skills/gamd/SKILL.md) | A learned graph-network force model for MD. | [BaratiLab/GAMD](https://github.com/BaratiLab/GAMD) | [link](https://arxiv.org/abs/2112.03383) |
| [`denoise-pretrain-potential`](skills/denoise-pretrain-potential/SKILL.md) | A pretrained neural potential or wants to pretrain one with limited labels. | [yuyangw/Denoise-Pretrain-ML-Potential](https://github.com/yuyangw/Denoise-Pretrain-ML-Potential) | [link](https://doi.org/10.1021/acs.jctc.3c00289) |
| [`distmlip`](skills/distmlip/SKILL.md) | MLIP simulation on a system too large for one GPU. | [AegisIK/DistMLIP](https://github.com/AegisIK/DistMLIP) | [link](https://arxiv.org/abs/2506.02023) |
| [`namd-agent`](skills/namd-agent/SKILL.md) | An agent to set up and analyse NAMD3 biomolecular MD. | [BaratiLab/NAMD_AGENT](https://github.com/BaratiLab/NAMD_AGENT) | [link](https://doi.org/10.1039/d6dd00535g) |

### Nanoconfinement and membranes

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`ionnet`](skills/ionnet/SKILL.md) | Predicted ion concentration profiles under nanoconfinement. | [zcao0420/IonNet](https://github.com/zcao0420/IonNet) | [link](https://arxiv.org/abs/2304.04896) |
| [`graphene-rl`](skills/graphene-rl/SKILL.md) | Nanopore designs for desalination from the published agent. | [BaratiLab/Graphene-RL](https://github.com/BaratiLab/Graphene-RL) | [link](https://doi.org/10.1038/s41699-021-00246-9) |

## Requirements

**To run a skill's setup script:** `git` and `curl`; `unzip` for the skills that download zip files; `git-lfs` for `transpolymer`. The script installs nothing else.

**Options:** `sh scripts/setup.sh --no-weights` skips the model downloads. `--with-data` also downloads the datasets that the README points to (`gamd`, `gpt-molberta`, `molclr` and `multi-view`; `multi-view` is about 9.4 GB). Each skill page states what is downloaded and how large it is.

**What each tool needs** is on its skill page:

- Its Python environment (conda or uv), often an older Python or PyTorch than your default.
- A GPU for training and for several agents.
- Accounts, licenses or keys: Thermo-Calc for `alloy-evaluation-agents`; OpenAI and Materials Project keys for `matsci-llm-agents`; an OpenAI key for `gpt-molberta`; a Perplexity key for `catalyst-agent`; NAMD3 for `namd-agent`.
- Files the authors share only on request or outside plain downloads: `catberta` checkpoints and its full dataset; the fine-tuning datasets of `denoise-pretrain-potential`.

## Repository layout

```
skills/<skill-name>/SKILL.md    skill: source, setup, usage, limitations
skills/<skill-name>/scripts/setup.sh   downloads the tool at its pinned commit
_template/SKILL.md              starter for a new skill (ignored by the installer)
docs/                           documentation site (GitHub Pages)
```

## About this collection

- **Pointers to the original tools.** Every skill points to a tool in its authors' own repository and to its published paper, so you work with the authors' code and their documentation.
- **Straight from the README.** Setup and run commands are taken from each tool's README as read on 2026-12-08. If a repository has changed since, its README is the up-to-date reference.
- **Each skill states what the tool needs.** Where a README names a GPU, a specific Python, PyTorch or CUDA version, or data and checkpoints to download or request, the skill page says so up front, so you can plan before you start.
- **Results belong to the tools.** Outputs come from the authors' code; the paper linked on each page is the one to cite.
- **Papers with public code.** The collection covers the lab's published work that has a public repository, and grows as new tools are released.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Citing

Cite the paper of each tool you use; its skill page links it. This repository only points to them.

## License

MIT, for the skill pages in this repository. Each tool keeps its own license; see its repository.
