---
name: catalyst-agent
description: "LLM agent for catalyst screening, exposed as five MCP stdio servers: CIF resources, structure retrieval, structure modification, energy evaluation and Perplexity deep research. Reaction files for CO2RR, NRR and ORR are included. Use when the user wants an agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction. Wraps the published tool at https://github.com/BaratiLab/Catalyst_agent."
metadata:
  group: "Catalysis"
  order: 3
  tagline: "MCP servers for catalyst screening: structure retrieval, modification and energy evaluation"
  venue: "arXiv:2603.01311"
---

# catalyst-agent

LLM agent for catalyst screening, exposed as five MCP stdio servers: CIF resources, structure retrieval, structure modification, energy evaluation and Perplexity deep research. Reaction files for CO2RR, NRR and ORR are included.

## Source

- Code: <https://github.com/BaratiLab/Catalyst_agent>
- License: MIT
- Pinned commit: `dbaf91853913173127a275137f58a7f91816e00a` on `main`
- Paper: [Chandrasekhar, Ock, Barati Farimani, arXiv:2603.01311](https://arxiv.org/abs/2603.01311)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants an agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Pull the silver crystal from the database, slice it along (111), and get binding energies for oxygen."
- "For CO2 reduction, pull bulk structures, cut the facets and evaluate adsorption energies with MCP servers."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 21 MB of files) into `~/.cache/materials-skills/catalyst-agent` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Also needed

The script does not fetch these. You provide them:

- `PERPLEXITY_API_KEY` for the Perplexity server. `energy_evaluation_server` uses the bundled `fairchem`; see its README for model weights.

## Setup

uv and Python 3.11. Install per server directory:
```bash
cd <server_dir>
uv sync --python 3.11
```

Set `PYTHONPATH` to the clone's `fairchem/src` when starting or registering the energy evaluation and structure modification servers:

```bash
PYTHONPATH="${MATERIALS_SKILLS_HOME:-$HOME/.cache/materials-skills}/catalyst-agent/fairchem/src"
```

## Usage

```bash
cd <server_dir>
uv run python main.py
```

Servers are `cif_file_resource_server`, `structure_retrieval_server`, `structure_modification_server`, `energy_evaluation_server` and `perplexity_deep_research`. Register them with your MCP client; see `README_MCP_SERVERS.md` for each server's tools. For registering with a specific client (Claude Code, Codex, a JSON config), see the `materials-skills-guide` skill.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- `energy_evaluation_server` ships with a `fairchem` directory; check its README for model weights and access.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
