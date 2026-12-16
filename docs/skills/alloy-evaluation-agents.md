---
title: alloy-evaluation-agents
parent: Skills
nav_order: 18
---

# alloy-evaluation-agents

Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`).

| Field | Value |
|---|---|
| Code | [BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) |
| Pinned commit | `4b46d6a53245` on `main` |
| License | MIT |
| Paper | [Agentic additive manufacturing alloy evaluation, Additive Manufacturing Letters (2026)](https://doi.org/10.1016/j.addlet.2026.100355) |
| Group | Alloys and additive manufacturing |
| README read | 2026-12-08 |

## When to use

Use this when the user has Thermo-Calc and wants an agent workflow for alloy evaluation.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "I own a Thermo-Calc license and want automated checks on candidate printable alloys."
- "I have Thermo-Calc. Set up the agent workflow that evaluates alloys for additive manufacturing."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 107 MB of files) into `~/.cache/materials-skills/alloy-evaluation-agents` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Also needed

The script does not fetch these. You provide them:

- Thermo-Calc 2025B with TC-Python, which is licensed software.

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

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- Needs a Thermo-Calc license.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation#readme) if it differs. Skill source: [`skills/alloy-evaluation-agents/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/alloy-evaluation-agents/SKILL.md).
