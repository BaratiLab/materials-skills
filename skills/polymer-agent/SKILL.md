---
name: polymer-agent
description: "MCP server for polymer inverse design and property optimization: single-property and multi-property constrained optimization, latent-space decoding and chemistry-aware constraints. Use when the user wants an agent that optimizes polymers toward property targets. Wraps the published tool at https://github.com/BaratiLab/Polymer-Agent."
metadata:
  group: "Polymers"
  order: 14
  tagline: "MCP server for polymer inverse design and property optimization"
  venue: "J. Chem. Inf. Model. 2026"
---

# polymer-agent

MCP server for polymer inverse design and property optimization: single-property and multi-property constrained optimization, latent-space decoding and chemistry-aware constraints.

## Source

- Code: <https://github.com/BaratiLab/Polymer-Agent>
- Pinned commit: `1aa2d636862838b92cc4fed63ae4fb027e9b0920` on `main`
- Paper: [Polymer-Agent: large language model agent for polymer design, J. Chem. Inf. Model. (2026)](https://doi.org/10.1021/acs.jcim.6c00343)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants an agent that optimizes polymers toward property targets.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Make a better polymer for a flexible battery electrolyte. You pick the target properties and iterate."
- "Optimize a polymer toward a target property with constraints on chemistry, using an agent."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 120 MB of files) into `~/.cache/materials-skills/polymer-agent` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. It also clones the companion repositories the README installs (`Vani-Nigam07/Polymer-Agent2`, `Vani-Nigam07/Polymer-Agent1`).

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Setup

It depends on two companion polymer libraries installed in editable mode, then uv. The script has already cloned the companions (`Polymer-Agent2` as `transpolymer-polyagent`, `Polymer-Agent1` as `open_macromolecule-polyagent`; the folder names are matched from each companion's `setup.py`).
```bash
pip install -e ./transpolymer-polyagent
pip install -e ./open_macromolecule-polyagent
uv sync
```

Update the paths in the configuration to your folders and register the server with your MCP client, as the README describes. For registering with a specific client (Claude Code, Codex, a JSON config), see the `materials-skills-guide` skill.

## Smallest run

The README documents no run smaller than the usage commands above.

## Limitations

- The README clones the two companions without a target folder, but its `pip install -e` lines expect `transpolymer-polyagent` and `open_macromolecule-polyagent`; the script clones them under those names.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README; the README takes precedence over this page.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
