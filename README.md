<p align="center"><img src="docs/img/banner.svg" alt="BaratiLab SciML Materials Skills: 25 Agent Skills for published materials tools" width="100%"></p>

<p align="center"><a href="https://baratilab.github.io/materials-skills/video.html"><img src="docs/media/preview_full.gif" width="100%" alt="Overview video: a Monday-morning scenario, then a tour of the skills"></a></p>

<p align="center"><b><a href="https://baratilab.github.io/materials-skills/video.html">&#9654; Watch the 2-minute video</a></b>: a scientist's Monday morning with the skills, then a tour of the library<br>
<sub>The preview shows the first 27 seconds. <a href="docs/media/ms_full.mp4">Download the full MP4</a> (2:24).</sub></p>

<p align="center">
<a href="https://baratilab.github.io/materials-skills/"><b>Documentation</b></a> &middot;
<a href="#install">Install</a> &middot;
<a href="#skills">Skills</a> &middot;
<a href="#workflows">Workflows</a> &middot;
<a href="docs/video.md">Video</a> &middot;
<a href="CONTRIBUTING.md">Contributing</a>
</p>

# BaratiLab SciML Materials Skills

BaratiLab SciML Materials Skills is a set of 25 [Agent Skills](https://skills.sh) that guide an AI agent through installing and running tools published by the [Barati Farimani Lab](https://github.com/BaratiLab) at Carnegie Mellon University and its collaborators. Each skill names the tool's repository, paper and license, includes a script that downloads the tool at a pinned commit, and gives the setup and run steps from that repository's README. The collection covers SciML tools from the lab and its collaborators; general libraries such as ASE, pymatgen and MACE come in as dependencies of those tools and have no skills of their own.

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

`--all` also installs `materials-skills-guide`, a routing skill that helps the agent choose between the tool skills and chain them. It runs nothing itself, so `--list` shows one more entry than the skill count.

## Ask for what you need

Install once (above), then describe the task in your own words. You do not need to name a skill or a tool.

1. **You ask**, for example: *"Where on this stepped copper surface does hydrogen prefer to sit?"*
2. **The agent matches your request to a skill** from its description. If several skills fit, or the request is vague, it asks which tool you mean; the routing guide helps it choose and chain skills.
3. **It runs the skill's `scripts/setup.sh`**, which downloads the authors' repository at a pinned commit, along with the public model files its README points to.
4. **It follows the tool's README**: setup, then a light check where the README documents one, then the run. If something cannot run in your environment (GPU, license, checkpoints), it is instructed to say so and give you the commands.
5. **You check** the output against the paper and your own data before relying on it.

What you may still need to do. After installing, you describe the task and the agent works through the tool's steps, but a first run can stop on:

- **Operating system and GPU.** Linux is not required for every skill, but several need it or an NVIDIA GPU. Each skill page has a Platform section.
- **Approvals.** `setup.sh` needs network access and writes to `~/.cache/materials-skills`. Your client may ask before running shell commands or downloading, and a sandbox may block them until you allow it.
- **Hardware and licenses.** Some tools need a GPU, a Thermo-Calc license, NAMD3, EMC and LAMMPS, or an API key. The skill's Also needed section lists them, and the agent is instructed to tell you what is missing.
- **Large downloads.** Model weights can be hundreds of megabytes. Datasets are opt-in (`--with-data`) and can be several gigabytes.
- **MCP servers.** `catalyst-agent`, `namd-agent`, `polymer-agent` and `alloy-evaluation-agents` expose MCP servers that must be registered with your client, which may mean a config edit and a restart. The routing guide lists the usual forms.
- **A new session.** Some clients only load newly installed skills in a new session.

These skills have not been tested end to end in a specific client such as Claude Code or Codex. The routing check is described in `tools/routing_eval/README.md`.

Requests and the skill each is meant to reach:

| You ask | Skill |
|---|---|
| Where on this stepped copper surface does hydrogen prefer to sit? | `adsorb-agent` |
| Our lab screens porous crystals for storing natural gas. Propose new candidates beyond the database. | `mofgpt` |
| Can you simulate how polypropylene turns glassy as it cools and tell me where it becomes rigid? | `polyjarvis` |
| There is a folder of 300 PDFs on high-entropy alloys; I want a clean table of strengths and temperatures. | `material-database-agent` |
| My GNN potential works on 5k atoms but runs out of memory at 500k. What are my options? | `distmlip` |

Tasks that need several tools, such as generating MOFs and then ranking them, are on the Workflows page. Each skill page lists example requests.

## Skills

<!-- skills-table:start -->

### Catalysis

| Skill | Description | Tool | Paper |
|---|---|---|---|
| [`catberta`](skills/catberta/SKILL.md) | Adsorption-energy prediction from text descriptions of adsorbate-catalyst systems | [hoon-ock/CatBERTa](https://github.com/hoon-ock/CatBERTa) | [ACS Catal. 2023](https://doi.org/10.1021/acscatal.3c04956) |
| [`adsorb-agent`](skills/adsorb-agent/SKILL.md) | LLM agent that finds the most stable adsorption configuration on a surface | [hoon-ock/CatalystAIgent](https://github.com/hoon-ock/CatalystAIgent) | [Digital Discovery 2026](https://doi.org/10.1039/d5dd00298b) |
| [`catalyst-agent`](skills/catalyst-agent/SKILL.md) | MCP servers for catalyst screening: structure retrieval, modification and energy evaluation | [BaratiLab/Catalyst_agent](https://github.com/BaratiLab/Catalyst_agent) | [arXiv:2603.01311](https://arxiv.org/abs/2603.01311) |
| [`multi-view`](skills/multi-view/SKILL.md) | Multimodal (text and graph) adsorption-energy prediction | [hoon-ock/multi-view](https://github.com/hoon-ock/multi-view) | [arXiv:2401.07408](https://arxiv.org/abs/2401.07408) |

### Crystals and molecules

| Skill | Description | Tool | Paper |
|---|---|---|---|
| [`auglichem`](skills/auglichem/SKILL.md) | Augmentation library for crystals and molecules, with benchmark datasets | [BaratiLab/AugLiChem](https://github.com/BaratiLab/AugLiChem) | [Mach. Learn.: Sci. Technol. 2022](https://doi.org/10.1088/2632-2153/ac9c84) |
| [`crystal-twins`](skills/crystal-twins/SKILL.md) | Self-supervised pretrained CGCNN for crystal property prediction | [RishikeshMagar/Crystal-Twins](https://github.com/RishikeshMagar/Crystal-Twins) | [npj Comput. Mater. 2022](https://doi.org/10.1038/s41524-022-00921-5) |
| [`matinformer`](skills/matinformer/SKILL.md) | Pretrained language model for crystals with interpretable attention | [hongshuh/MatInFormer](https://github.com/hongshuh/MatInFormer) | [arXiv:2308.16259](https://arxiv.org/abs/2308.16259) |
| [`pretrain-roost`](skills/pretrain-roost/SKILL.md) | Self-supervised pretraining for the composition-based Roost model | [hongshuh/PretrainRoost](https://github.com/hongshuh/PretrainRoost) | [J. Chem. Inf. Model. 2024 (matched)](https://doi.org/10.1021/acs.jcim.3c00919) |
| [`molclr`](skills/molclr/SKILL.md) | Pretrained molecular graph encoder | [yuyangw/MolCLR](https://github.com/yuyangw/MolCLR) | [Nat. Mach. Intell. 2022](https://doi.org/10.1038/s42256-022-00447-x) |
| [`gpt-molberta`](skills/gpt-molberta/SKILL.md) | Molecular property prediction from text descriptions | [Suryanarayanan-Balaji/GPT-MolBERTa](https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa) | [arXiv:2310.03030](https://doi.org/10.48550/arxiv.2310.03030) |

### Porous materials

| Skill | Description | Tool | Paper |
|---|---|---|---|
| [`moformer`](skills/moformer/SKILL.md) | MOF property prediction from MOFid strings, without a 3D structure | [zcao0420/MOFormer](https://github.com/zcao0420/MOFormer) | [JACS 2023](https://doi.org/10.1021/jacs.2c11420) |
| [`mofgpt`](skills/mofgpt/SKILL.md) | Generative design of MOFs with targeted properties | [srivathsanb14/MOFGPT](https://github.com/srivathsanb14/MOFGPT) | [J. Chem. Inf. Model. 2025](https://doi.org/10.1021/acs.jcim.5c01625) |

### Polymers

| Skill | Description | Tool | Paper |
|---|---|---|---|
| [`transpolymer`](skills/transpolymer/SKILL.md) | Polymer property prediction from SMILES with a pretrained transformer | [ChangwenXu98/TransPolymer](https://github.com/ChangwenXu98/TransPolymer) | [npj Comput. Mater. 2023](https://arxiv.org/abs/2209.01307) |
| [`polymer-agent`](skills/polymer-agent/SKILL.md) | MCP server for polymer inverse design and property optimization | [BaratiLab/Polymer-Agent](https://github.com/BaratiLab/Polymer-Agent) | [J. Chem. Inf. Model. 2026](https://doi.org/10.1021/acs.jcim.6c00343) |
| [`polyjarvis`](skills/polyjarvis/SKILL.md) | All-atom MD of amorphous polymers: density, glass transition and bulk modulus | [arz-2/PolyJarvis](https://github.com/arz-2/PolyJarvis) | [arXiv:2604.02537](https://arxiv.org/abs/2604.02537) |

### Alloys and additive manufacturing

| Skill | Description | Tool | Paper |
|---|---|---|---|
| [`alloybert`](skills/alloybert/SKILL.md) | Alloy property prediction from text descriptions | [cakshat/AlloyBERT](https://github.com/cakshat/AlloyBERT) | [Comput. Mater. Sci. 2024](https://doi.org/10.1016/j.commatsci.2024.113256) |
| [`meltpoolnet`](skills/meltpoolnet/SKILL.md) | Melt pool prediction models and datasets for metal additive manufacturing | [BaratiLab/MeltpoolNet](https://github.com/BaratiLab/MeltpoolNet) | [Additive Manufacturing 2022](https://doi.org/10.1016/j.addma.2022.102817) |
| [`alloy-evaluation-agents`](skills/alloy-evaluation-agents/SKILL.md) | Agent workflow for alloy evaluation (requires Thermo-Calc) | [BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) | [Additive Manufacturing Letters 2026](https://doi.org/10.1016/j.addlet.2026.100355) |

### Data and literature

| Skill | Description | Tool | Paper |
|---|---|---|---|
| [`material-database-agent`](skills/material-database-agent/SKILL.md) | Extraction of materials data from research articles | [BaratiLab/Material-Database-Agent](https://github.com/BaratiLab/Material-Database-Agent) | [arXiv:2605.04278](https://doi.org/10.48550/arxiv.2605.04278) |
| [`matsci-llm-agents`](skills/matsci-llm-agents/SKILL.md) | LLM agent coordinating materials databases and simulation tools | [cakshat/MatSci-LLM-Agents](https://github.com/cakshat/MatSci-LLM-Agents) | [Commun. Mater. 2026](https://doi.org/10.1038/s43246-025-00994-x) |

### Simulation

| Skill | Description | Tool | Paper |
|---|---|---|---|
| [`gamd`](skills/gamd/SKILL.md) | Learned graph-network force model for molecular dynamics | [BaratiLab/GAMD](https://github.com/BaratiLab/GAMD) | [arXiv:2112.03383](https://arxiv.org/abs/2112.03383) |
| [`denoise-pretrain-potential`](skills/denoise-pretrain-potential/SKILL.md) | Denoise pretraining of GNN potentials for molecules | [yuyangw/Denoise-Pretrain-ML-Potential](https://github.com/yuyangw/Denoise-Pretrain-ML-Potential) | [J. Chem. Theory Comput. 2023](https://doi.org/10.1021/acs.jctc.3c00289) |
| [`distmlip`](skills/distmlip/SKILL.md) | Multi-GPU inference for machine-learned interatomic potentials | [AegisIK/DistMLIP](https://github.com/AegisIK/DistMLIP) | [arXiv:2506.02023](https://arxiv.org/abs/2506.02023) |
| [`namd-agent`](skills/namd-agent/SKILL.md) | MCP server for building, running and analysing NAMD3 MD workflows | [BaratiLab/NAMD_AGENT](https://github.com/BaratiLab/NAMD_AGENT) | [Digital Discovery 2026](https://doi.org/10.1039/d6dd00535g) |

### Nanoconfinement

| Skill | Description | Tool | Paper |
|---|---|---|---|
| [`ionnet`](skills/ionnet/SKILL.md) | Ion concentration profiles under nanoconfinement | [zcao0420/IonNet](https://github.com/zcao0420/IonNet) | [arXiv:2304.04896](https://arxiv.org/abs/2304.04896) |

<!-- skills-table:end -->

## Workflows

Tasks that chain several skills. The [Workflows page](https://baratilab.github.io/materials-skills/workflows.html) gives the steps, what the agent carries between tools, and a prompt for each.

| Task | Skills |
|---|---|
| Design a MOF for a target property | [`mofgpt`](skills/mofgpt/SKILL.md) &rarr; [`moformer`](skills/moformer/SKILL.md) |
| From polymer property prediction to simulation | [`transpolymer`](skills/transpolymer/SKILL.md) &rarr; [`polymer-agent`](skills/polymer-agent/SKILL.md) &rarr; [`polyjarvis`](skills/polyjarvis/SKILL.md) |
| Find and score adsorption configurations on a catalyst | [`catalyst-agent`](skills/catalyst-agent/SKILL.md) &rarr; [`adsorb-agent`](skills/adsorb-agent/SKILL.md) &rarr; [`catberta`](skills/catberta/SKILL.md) &rarr; [`multi-view`](skills/multi-view/SKILL.md) |
| From papers to alloy evaluation | [`material-database-agent`](skills/material-database-agent/SKILL.md) &rarr; [`alloybert`](skills/alloybert/SKILL.md) &rarr; [`meltpoolnet`](skills/meltpoolnet/SKILL.md) &rarr; [`alloy-evaluation-agents`](skills/alloy-evaluation-agents/SKILL.md) |
| Train on few labels with self-supervised pretraining | [`auglichem`](skills/auglichem/SKILL.md) &rarr; [`crystal-twins`](skills/crystal-twins/SKILL.md) &rarr; [`molclr`](skills/molclr/SKILL.md) |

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
skills/<skill-name>/SKILL.md            skill: source, setup, usage, limitations
skills/<skill-name>/scripts/setup.sh    downloads the tool at its pinned commit
skills/materials-skills-guide/SKILL.md  routing skill: which skill fits which task, and how to chain them
_template/                              starter files for a new skill (ignored by the installer)
tools/sync_docs.py                      regenerates the docs pages and tables from the skills
tools/install_check/                      installs each tool on Linux (CPU), run by the Install check workflow
docs/                                   documentation site (GitHub Pages), generated from the skills
```

## About this collection

- **Pointers to the original tools.** Every skill points to a tool in its authors' own repository and to its published paper, so you work with the authors' code and their documentation.
- **Based on the README.** Setup and run commands come from each tool's README as read on 2026-12-08. Where the published instructions do not install or run as written, the skill page gives the change and says why. If a repository has changed since, its README is the up-to-date reference.
- **Each skill states what the tool needs.** Where a README names a GPU, a specific Python, PyTorch or CUDA version, or data and checkpoints to download or request, the skill page says so up front, so you can plan before you start.
- **Results belong to the tools.** Outputs come from the authors' code; the paper linked on each page is the one to cite.
- **Papers with public code.** The collection covers the lab's published work that has a public repository, and grows as new tools are released.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Citing

Cite the paper of each tool you use; its skill page links it. This repository only points to them.

## License

MIT, for the skill pages in this repository. Each tool keeps its own license; see its repository.
