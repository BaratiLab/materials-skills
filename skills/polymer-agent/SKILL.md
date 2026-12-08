---
name: polymer-agent
description: MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints. Use when the user wants an agent that optimises polymers towards property targets. Wraps the published tool at https://github.com/BaratiLab/Polymer-Agent.
---

# polymer-agent

MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints.

## Source

- Code: <https://github.com/BaratiLab/Polymer-Agent>
- Pinned commit: `84b3e6d9209ed639ed1b0150c0f1808eca2d3262` on `main`
- Paper: [Polymer-Agent: large language model agent for polymer design, J. Chem. Inf. Model. (2026)](https://doi.org/10.1021/acs.jcim.6c00343)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants an agent that optimises polymers towards property targets.

## Get the tool

Run the script in this skill's folder. It clones the authors' repository (about 120 MB of files) into `~/.cache/materials-skills/polymer-agent` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages.

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Also needed

The script does not fetch these:

- The README's install also clones `Vani-Nigam07/Polymer-Agent1` and `Polymer-Agent2` and a `BARATI-LAB/polyagent` repository that does not exist under that name, and its `pip install -e` paths do not match the cloned folder names. Follow the README, adjusting the paths, or ask the authors.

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

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
