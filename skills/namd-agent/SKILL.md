---
name: namd-agent
description: MCP server for building, running and analysing molecular-dynamics workflows with HTMD/MoleculeKit and NAMD3: protein in water, protein-ligand, protein-protein, protein-nucleic-acid and protein-membrane systems, plus trajectory analysis, QA and PyMOL/ffmpeg visualisation. Use when the user wants an agent to set up and analyse NAMD3 biomolecular MD. This skill points to the published tool at https://github.com/BaratiLab/NAMD_AGENT; it does not reimplement it.
---

# namd-agent

MCP server for building, running and analysing molecular-dynamics workflows with HTMD/MoleculeKit and NAMD3: protein in water, protein-ligand, protein-protein, protein-nucleic-acid and protein-membrane systems, plus trajectory analysis, QA and PyMOL/ffmpeg visualisation.

## Source

- Code: <https://github.com/BaratiLab/NAMD_AGENT>
- Licence: MIT
- Paper: [Automating MD simulations for proteins using large language models: NAMD-agent](https://github.com/BaratiLab/NAMD_AGENT)

## When to use

Use this when the user wants an agent to set up and analyse NAMD3 biomolecular MD.

## Setup (from the repository README)

```bash
git clone https://github.com/BaratiLab/NAMD_AGENT.git
cd NAMD_AGENT
conda create --name namd-agent --override-channels --channel acellera --channel conda-forge --file requirements.txt
conda activate namd-agent
mkdir -p runtime
unzip -q htmd-mcp-server.zip -d runtime
export HTMD_MCP_DIR="$PWD/runtime/htmd-mcp-server"
export HTMD_ENV_DIR="$CONDA_PREFIX"
```

`main.py` is the stdio MCP server; register it with your MCP client as the README describes. The README expects `obabel`, `pymol` and `ffmpeg` on the path.

## Caveats

- Biomolecular (protein) MD rather than materials.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
