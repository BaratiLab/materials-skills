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

## Using a skill

1. **Install** the skills you need (see above).
2. **Ask** for the task in plain language, for example: *"Set up TransPolymer and fine-tune it on my polymer CSV."*
3. **The agent** reads the matching skill and runs its `scripts/setup.sh`, which downloads the authors' repository at a pinned commit. It then follows the tool's own setup and run steps from its README. If something cannot run in your environment (GPU, license, checkpoints), it is instructed to say so and give you the commands.
4. **You** check the tool's output against the paper and your own data before relying on it.

## Requirements

Installing a skill requires only the installer. Each tool has its own requirements, listed on its skill page. Common ones:

- Python environments pinned by the tool (conda or uv), often an older Python or PyTorch than your default.
- A GPU for training and for several agents.
- Accounts or licenses for particular tools: Thermo-Calc for `alloy-evaluation-agents`; OpenAI and Materials Project API keys for `matsci-llm-agents`.
- Disk space for the downloaded repository: most are small, a few are large (`moformer` is about 740 MB).
- Checkpoints or datasets that the README says are downloaded separately or available on request (for example `catberta`).

## What a skill page contains

Every skill page has the same sections: source (repository, pinned commit, license, paper, date the README was read), when to use it, how to get the tool, setup, usage, limitations stated by the authors, and instructions for the agent. Commands are copied from the tool's README; follow the README if it differs.
