---
title: alloy-evaluation-agents
parent: Skills
nav_order: 14
---

# alloy-evaluation-agents

Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`).

| Field | Value |
|---|---|
| Code | [BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) |
| Licence | MIT |
| Paper | [Multi-agent MCP workflow for additive manufacturing alloy evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) |
| Group | Alloys and additive manufacturing |
| README read | 2026-12-08 |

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

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation#readme) if it differs. Skill source: [`skills/alloy-evaluation-agents/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/alloy-evaluation-agents/SKILL.md).
