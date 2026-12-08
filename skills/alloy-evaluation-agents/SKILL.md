---
name: alloy-evaluation-agents
description: Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`). Use when the user has Thermo-Calc and wants an agent workflow for alloy evaluation. This skill points to the published tool at https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation; it does not reimplement it.
---

# alloy-evaluation-agents

Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`).

## Source

- Code: <https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation>
- Licence: MIT
- Paper: [Multi-agent MCP workflow for additive manufacturing alloy evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation)

## When to use

Use this when the user has Thermo-Calc and wants an agent workflow for alloy evaluation.

## Setup (from the repository README)

Requires Thermo-Calc 2025B with TC-Python (set `TC25B_HOME`, `LSHOST`, `JAVA_HOME`) and uv:
```bash
uv sync
```

## Run

```bash
uv run main.py <client>
```

`<client>` is the LLM client to install the MCP tools into (Claude Desktop, Claude Code, VS Code and others, per the README).

## Caveats

- Needs a Thermo-Calc licence.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
