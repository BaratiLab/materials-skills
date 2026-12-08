---
title: Home
nav_order: 1
---

# Materials Skills

Agent Skills that point an AI agent at the tools published by the Barati Farimani Lab and its collaborators. Each skill is a `SKILL.md` that names the published repository, its licence and paper, and the install and run steps from that repository's own README. The repository contains no scripts of its own: the tools do the work, and the agent is told to run them as published rather than write substitutes.

## Install

```bash
npx skills add BaratiLab/materials-skills --all
```

Or one skill: `npx skills add BaratiLab/materials-skills --skill transpolymer`.

## Read this before relying on a skill

- Install and run steps are copied from each tool's README. The tools were not installed or run when these pages were written.
- Several tools need a GPU, a commercial licence (Thermo-Calc), or checkpoints that the README says are available on request. The skill says so where the README does.
- Lab papers without a public repository (for example Text to Band Gap and the ionic-liquid CO2 model) have no skill here, and neither do repositories with no published paper.
