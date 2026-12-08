---
name: catalyst-agent
description: LLM agent for catalyst screening, exposed as five MCP stdio servers: CIF resources, structure retrieval, structure modification, energy evaluation and Perplexity deep research. Reaction files for CO2RR, NRR and ORR are included. Use when the user wants an agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction. This skill points to the published tool at https://github.com/BaratiLab/Catalyst_agent; it does not reimplement it.
---

# catalyst-agent

LLM agent for catalyst screening, exposed as five MCP stdio servers: CIF resources, structure retrieval, structure modification, energy evaluation and Perplexity deep research. Reaction files for CO2RR, NRR and ORR are included.

## Source

- Code: <https://github.com/BaratiLab/Catalyst_agent>
- Licence: MIT
- Paper: [Chandrasekhar, Ock, Barati Farimani, arXiv:2603.01311](https://arxiv.org/abs/2603.01311)

## When to use

Use this when the user wants an agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction.

## Setup (from the repository README)

Python 3.10+ and uv. Install per server directory:
```bash
cd <server_dir>
uv sync
```

## Run

```bash
cd <server_dir>
uv run python main.py
```

Servers are `cif_file_resource_server`, `structure_retrieval_server`, `structure_modification_server`, `energy_evaluation_server` and `perplexity_deep_research`. Register them with your MCP client; see `README_MCP_SERVERS.md` for each server's tools.

## Caveats

- `energy_evaluation_server` ships with a `fairchem` directory; check its README for model weights and access.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
