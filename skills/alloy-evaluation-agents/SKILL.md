---
name: alloy-evaluation-agents
description: Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`). Use when the user has Thermo-Calc and wants an agent workflow for alloy evaluation. Wraps the published tool at https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation.
---

# alloy-evaluation-agents

Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`).

## Source

- Code: <https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation>
- Licence: MIT
- Paper: [Multi-agent MCP workflow for additive manufacturing alloy evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user has Thermo-Calc and wants an agent workflow for alloy evaluation.

## Setup

Requires Thermo-Calc 2025B with TC-Python (set `TC25B_HOME`, `LSHOST`, `JAVA_HOME`) and uv:
```bash
uv sync
```

## Usage

```bash
uv run main.py <client>
```

`<client>` is the LLM client to install the MCP tools into (Claude Desktop, Claude Code, VS Code and others, per the README).

## Limitations

- Needs a Thermo-Calc licence.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
