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

## Using a skill

1. **Install** the skills you need (see above).
2. **Ask** for the task in plain language, for example: *"Set up TransPolymer and fine-tune it on my polymer CSV."*
3. **The agent** reads the matching skill and runs its `scripts/setup.sh`, which downloads the authors' repository at a pinned commit, along with the public model files its README points to. It then follows the tool's own setup and run steps from its README. If something cannot run in your environment (GPU, license, checkpoints), it is instructed to say so and give you the commands.
4. **You** check the tool's output against the paper and your own data before relying on it.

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
