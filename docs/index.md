---
title: Home
nav_order: 1
---

# Materials Skills

Materials Skills is a set of 26 [Agent Skills](https://skills.sh) that guide an AI agent through installing and running tools published by the [Barati Farimani Lab](https://github.com/BaratiLab) at Carnegie Mellon University and its collaborators. Each skill is a `SKILL.md` that names the tool's repository, paper and licence, and gives the setup and run steps from that repository's README.

## Scope

- This repository contains no scientific code of its own. Each skill points to a tool in its authors' repository.
- Setup and run commands are copied from each README as read on 2026-12-08. They have not been executed by the maintainers of this repository, so repositories may have changed and some may fail on a given system.
- Many tools pin older Python, PyTorch or CUDA versions, need a GPU, or depend on data or checkpoints that must be downloaded or requested from the authors. Each skill page states what its README says.
- Results come from the tools and are the authors' to describe; cite the paper linked on each page.
- A lab paper appears here only if it has a public repository. A repository appears only if it has a published paper; `pretrain-roost` is the exception, and its page says how the paper was matched.

## Quick start

```bash
npx skills add BaratiLab/materials-skills --all
```

Browse the [skills](skills/) or see [which skill you need](use-cases.md). New to skills? Read [Getting started](getting-started.md).
