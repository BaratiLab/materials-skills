---
name: catalyst-agent
description: LLM agent for catalyst screening, exposed as five MCP stdio servers: CIF resources, structure retrieval, structure modification, energy evaluation and Perplexity deep research. Reaction files for CO2RR, NRR and ORR are included. Use when the user wants an agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction. Wraps the published tool at https://github.com/BaratiLab/Catalyst_agent.
---

# catalyst-agent

LLM agent for catalyst screening, exposed as five MCP stdio servers: CIF resources, structure retrieval, structure modification, energy evaluation and Perplexity deep research. Reaction files for CO2RR, NRR and ORR are included.

## Source

- Code: <https://github.com/BaratiLab/Catalyst_agent>
- License: MIT
- Paper: [Chandrasekhar, Ock, Barati Farimani, arXiv:2603.01311](https://arxiv.org/abs/2603.01311)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants an agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction.

## Setup

Python 3.10+ and uv. Install per server directory:
```bash
cd <server_dir>
uv sync
```

## Usage

```bash
cd <server_dir>
uv run python main.py
```

Servers are `cif_file_resource_server`, `structure_retrieval_server`, `structure_modification_server`, `energy_evaluation_server` and `perplexity_deep_research`. Register them with your MCP client; see `README_MCP_SERVERS.md` for each server's tools.

## Limitations

- `energy_evaluation_server` ships with a `fairchem` directory; check its README for model weights and access.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
