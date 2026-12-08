---
name: polymer-agent
description: MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints. Use when the user wants an agent that optimises polymers towards property targets. This skill points to the published tool at https://github.com/BaratiLab/Polymer-Agent; it does not reimplement it.
---

# polymer-agent

MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints.

## Source

- Code: <https://github.com/BaratiLab/Polymer-Agent>
- Paper: [Polymer-Agent: LLM agent for polymer discovery](https://github.com/BaratiLab/Polymer-Agent)

## When to use

Use this when the user wants an agent that optimises polymers towards property targets.

## Setup (from the repository README)

It depends on two local polymer libraries installed in editable mode, then uv:
```bash
git clone https://github.com/Vani-Nigam07/Polymer-Agent1
git clone https://github.com/Vani-Nigam07/Polymer-Agent2
pip install -e ./transpolymer-polyagent
pip install -e ./open_macromolecule-polyagent
git clone https://github.com/BARATI-LAB/polyagent.git
uv sync
```

Update the paths in the configuration to your folders and register the server with your MCP client, as the README describes.

## Caveats

- The install steps above are copied from the README as published; check them against the current repository before relying on the clone URLs.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
