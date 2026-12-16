---
name: namd-agent
description: "MCP server for building, running and analyzing molecular-dynamics workflows with HTMD/MoleculeKit and NAMD3: protein in water, protein-ligand, protein-protein, protein-nucleic-acid and protein-membrane systems, plus trajectory analysis, QA and PyMOL/ffmpeg visualisation. Use when the user wants an agent to set up and analyze NAMD3 biomolecular MD. Wraps the published tool at https://github.com/BaratiLab/NAMD_AGENT."
metadata:
  group: "Simulation"
  order: 24
  tagline: "MCP server for building, running and analysing NAMD3 MD workflows"
  venue: "Digital Discovery 2026"
---

# namd-agent

MCP server for building, running and analyzing molecular-dynamics workflows with HTMD/MoleculeKit and NAMD3: protein in water, protein-ligand, protein-protein, protein-nucleic-acid and protein-membrane systems, plus trajectory analysis, QA and PyMOL/ffmpeg visualisation.

## Source

- Code: <https://github.com/BaratiLab/NAMD_AGENT>
- License: MIT
- Pinned commit: `24c35a88fdad57f8e2f23bbde94ab7bb1c410a79` on `main`
- Paper: [Automating MD simulations for proteins using large language models: NAMD-agent, Digital Discovery (2026)](https://doi.org/10.1039/d6dd00535g)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants an agent to set up and analyze NAMD3 biomolecular MD.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "I want to hand an LLM a protein structure and have it set up a ligand-bound simulation."
- "Set up and run NAMD3 for a protein in water with an agent, then analyze the trajectory."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 0 MB of files) into `~/.cache/materials-skills/namd-agent` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The README recommends Linux x86-64, on which its requirements were tested by the authors. A GPU build of NAMD3 is recommended.

## Also needed

The script does not fetch these. You provide them:

- NAMD3, from the official NAMD distribution; set `NAMD3_BIN` to its path as the README describes. Some steps need network access (RCSB PDB, SwissParam).

## Setup

```bash
conda create --name namd-agent --override-channels --channel acellera --channel conda-forge --file requirements.txt
conda activate namd-agent
mkdir -p runtime
unzip -q htmd-mcp-server.zip -d runtime
export HTMD_MCP_DIR="$PWD/runtime/htmd-mcp-server"
export HTMD_ENV_DIR="$CONDA_PREFIX"
```

`main.py` is the stdio MCP server. The README gives this entry for the JSON configuration of an MCP client; replace every placeholder with an absolute path, because many clients do not expand `~` or shell variables:

```json
{
  "mcpServers": {
    "namd-agent": {
      "type": "stdio",
      "command": "/absolute/path/to/environment/bin/python",
      "args": ["/absolute/path/to/NAMD_AGENT/runtime/htmd-mcp-server/main.py"],
      "env": {
        "HTMD_PYTHON": "/absolute/path/to/environment/bin/python",
        "NAMD3_BIN": "/absolute/path/to/namd3",
        "OBABEL_BIN": "/absolute/path/to/environment/bin/obabel",
        "PYMOL_BIN": "/absolute/path/to/environment/bin/pymol",
        "FFMPEG_BIN": "/absolute/path/to/environment/bin/ffmpeg",
        "HTMD_MCP_SWISSPARAM_CACHE": "/absolute/path/to/NAMD_AGENT/runtime/swissparam_cache",
        "HTMD_MCP_LOG": "INFO"
      }
    }
  }
}
```

Restart the client after editing its configuration. `HTMD_PYTHON` and `NAMD3_BIN` are the essential variables. For registering with a specific client (Claude Code, Codex, a JSON config), see the `materials-skills-guide` skill.

## Smallest run

**Light check, not the tool's main run.** Installation and connection checks. They do not build or run a simulation.

The README gives an offline check and a network smoke test. With the environment variables from its setup section:

```bash
"$HTMD_ENV_DIR/bin/python" -m py_compile "$HTMD_MCP_DIR/main.py" "$HTMD_MCP_DIR/functions.py"
PYTHONPATH="$HTMD_MCP_DIR" "$HTMD_ENV_DIR/bin/python" -c "import main; print('MCP server import OK')"
```

With network access, the README's dispatcher test fetches ubiquitin from the RCSB PDB service:

```bash
mkdir -p runtime/smoke_test
cd runtime/htmd-mcp-server
"$HTMD_ENV_DIR/bin/python" functions.py fetch_pdb '{"pdb_id":"1UBQ","out_dir":"../smoke_test"}'
```

The README says not to start `main.py` directly as a smoke test, because it opens a stdio MCP loop.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
