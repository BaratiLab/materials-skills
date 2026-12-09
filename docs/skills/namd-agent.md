---
title: namd-agent
parent: Skills
nav_order: 24
---

# namd-agent

MCP server for building, running and analyzing molecular-dynamics workflows with HTMD/MoleculeKit and NAMD3: protein in water, protein-ligand, protein-protein, protein-nucleic-acid and protein-membrane systems, plus trajectory analysis, QA and PyMOL/ffmpeg visualisation.

| Field | Value |
|---|---|
| Code | [BaratiLab/NAMD_AGENT](https://github.com/BaratiLab/NAMD_AGENT) |
| Pinned commit | `24c35a88fdad` on `main` |
| License | MIT |
| Paper | [Automating MD simulations for proteins using large language models: NAMD-agent, Digital Discovery (2026)](https://doi.org/10.1039/d6dd00535g) |
| Group | Simulation |
| README read | 2026-12-08 |

## When to use

Use this when the user wants an agent to set up and analyze NAMD3 biomolecular MD.

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 0 MB of files) into `~/.cache/materials-skills/namd-agent` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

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

`main.py` is the stdio MCP server; register it with your MCP client as the README describes. The README expects `obabel`, `pymol` and `ffmpeg` on the path.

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

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/BaratiLab/NAMD_AGENT#readme) if it differs. Skill source: [`skills/namd-agent/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/namd-agent/SKILL.md).
