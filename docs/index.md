---
title: Home
nav_order: 1
---

# Materials Skills

Materials Skills is a set of 26 [Agent Skills](https://skills.sh) that guide an AI agent through installing and running tools published by the [Barati Farimani Lab](https://github.com/BaratiLab) at Carnegie Mellon University and its collaborators. Each skill names the tool's repository, paper and license, includes a script that downloads the tool at a pinned commit, and gives the setup and run steps from that repository's README.

## Quick start

```bash
npx skills add BaratiLab/materials-skills --all
```

Then ask for what you need in plain language, for example *"Where on this stepped copper surface does hydrogen prefer to sit?"*. The agent picks the matching skill, downloads the tool and follows its README. See [Getting started](getting-started.md) for the steps, the [workflows](workflows.html) for tasks that chain several tools, or browse the [skills by task](skills/).

## About this collection

- **Pointers to the original tools.** Every skill points to a tool in its authors' own repository and to its published paper, so you work with the authors' code and their documentation.
- **Straight from the README.** Setup and run commands are taken from each tool's README as read on 2026-12-08. If a repository has changed since, its README is the up-to-date reference.
- **Each skill states what the tool needs.** Where a README names a GPU, a specific Python, PyTorch or CUDA version, or data and checkpoints to download or request, the skill page says so up front, so you can plan before you start.
- **Results belong to the tools.** Outputs come from the authors' code; the paper linked on each page is the one to cite.
- **Papers with public code.** The collection covers the lab's published work that has a public repository, and grows as new tools are released.
