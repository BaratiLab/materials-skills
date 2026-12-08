---
name: polymer-agent
description: MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints. Use when the user wants an agent that optimises polymers towards property targets. Wraps the published tool at https://github.com/BaratiLab/Polymer-Agent.
---

# polymer-agent

MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints.

## Source

- Code: <https://github.com/BaratiLab/Polymer-Agent>
- Paper: [Polymer-Agent: large language model agent for polymer design, J. Chem. Inf. Model. (2026)](https://doi.org/10.1021/acs.jcim.6c00343)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants an agent that optimises polymers towards property targets.

## Setup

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

## Limitations

- The install steps above are copied from the README as published; check them against the current repository before relying on the clone URLs.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
