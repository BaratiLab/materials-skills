---
title: polymer-agent
parent: Skills
nav_order: 10
---

# polymer-agent

MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints.

| Field | Value |
|---|---|
| Code | [BaratiLab/Polymer-Agent](https://github.com/BaratiLab/Polymer-Agent) |
| Paper | [Polymer-Agent: large language model agent for polymer design, J. Chem. Inf. Model. (2026)](https://doi.org/10.1021/acs.jcim.6c00343) |
| Group | Polymers |
| README read | 2026-12-08 |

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

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/BaratiLab/Polymer-Agent#readme) if it differs. Skill source: [`skills/polymer-agent/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/polymer-agent/SKILL.md).
