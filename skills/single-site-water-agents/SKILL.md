---
name: single-site-water-agents
description: Research companion for an agent-discovered single-bead water model: frozen candidate c34, parameters, property comparison, LAMMPS plugin and example input, and the campaign source and audit. Use when the user wants the reported single-site water model or its validation protocol. This skill points to the published tool at https://github.com/BaratiLab/Single-Site-Water-AI-Agents; it does not reimplement it.
---

# single-site-water-agents

Research companion for an agent-discovered single-bead water model: frozen candidate c34, parameters, property comparison, LAMMPS plugin and example input, and the campaign source and audit.

## Source

- Code: <https://github.com/BaratiLab/Single-Site-Water-AI-Agents>
- Licence: GPL-2.0
- Paper: [Agentic swarm discovery of a single-site water molecule (repository, manuscript and supplement)](https://github.com/BaratiLab/Single-Site-Water-AI-Agents)

## When to use

Use this when the user wants the reported single-site water model or its validation protocol.

## Setup (from the repository README)

Download the 20 numbered release ZIPs plus `DATA_MANIFEST.json` and `Campaign-source-and-audit.zip` into the repository root. `python -m pip install numpy`.

## Run

```bash
python verify_results.py restored
```

Reproduces the c34 density and the five-state EOS central estimates. A LAMMPS smoke run needs a plugin-enabled LAMMPS and `python build_portable.py`; see `CAMPAIGN_REPRODUCTION.txt`.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
