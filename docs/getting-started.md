---
title: Getting started
nav_order: 2
---

# Getting started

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

## Platform requirements

| Skills | What their files say |
|---|---|
| `adsorb-agent` | Linux x86_64 and an NVIDIA GPU |
| `gamd` | NVIDIA GPU |
| `matinformer`, `pretrain-roost`, `ionnet` | environment file exported from Linux |
| `molclr`, `moformer`, `transpolymer`, `denoise-pretrain-potential` | CUDA builds, so Linux or Windows with an NVIDIA GPU |
| `namd-agent` | Linux x86-64 recommended |
| `polyjarvis`, `distmlip` | GPUs for real runs |
| `auglichem` | macOS is mentioned as well as Linux |
| all others | nothing stated |

This comes from reading each tool's README and dependency files. No skill has been run on a GPU machine yet.

## Install check

Each tool was installed at the pinned commit on a clean Linux x86_64 machine with CPU packages and then imported or given a light check ([run of 14 December 2026](https://github.com/BaratiLab/materials-skills/actions/runs/49304144298)). A pass does not mean the tool runs on a GPU or reproduces its paper.

| Skills | Result |
|---|---|
| `alloybert`, `auglichem`, `material-database-agent`, `namd-agent`, `polyjarvis` | passed; `polyjarvis` also passed its test suite |
| `adsorb-agent`, `catalyst-agent`, `matsci-llm-agents`, `mofgpt`, `meltpoolnet`, `distmlip`, `pretrain-roost`, `polymer-agent` | passed with the setup on the skill page, which differs from the authors' instructions |
| `alloy-evaluation-agents` | packages installed; Thermo-Calc not checked |
| `matinformer`, `ionnet` | environment built and a core library imported; the tool's own code not imported |
| `catberta`, `crystal-twins`, `moformer`, `transpolymer`, `gamd`, `denoise-pretrain-potential`, `multi-view`, `molclr`, `gpt-molberta` | no dependency file to install from |

The download links used by the setup scripts all responded when checked.

## Requirements

**To run a skill's setup script:** `git` and `curl`; `unzip` for the skills that download zip files; `git-lfs` for `transpolymer`. The script installs nothing else.

**Options:** `sh scripts/setup.sh --no-weights` skips the model downloads. `--with-data` also downloads the datasets that the README points to (`gamd`, `gpt-molberta`, `molclr` and `multi-view`; `multi-view` is about 9.4 GB). Each skill page states what is downloaded and how large it is.

**What each tool needs** is on its skill page:

- Its Python environment (conda or uv), often an older Python or PyTorch than your default.
- A GPU for training and for several agents.
- Accounts, licenses or keys: Thermo-Calc for `alloy-evaluation-agents`; OpenAI and Materials Project keys for `matsci-llm-agents`; an OpenAI key for `gpt-molberta`; a Perplexity key for `catalyst-agent`; NAMD3 for `namd-agent`.
- Files the authors share only on request or outside plain downloads: `catberta` checkpoints and its full dataset; the fine-tuning datasets of `denoise-pretrain-potential`.

## What a skill page contains

Every skill page has the same sections: source (repository, pinned commit, license, paper, date the README was read), when to use it, how to get the tool, setup, usage, limitations stated by the authors, and instructions for the agent. Commands are copied from the tool's README; follow the README if it differs.
