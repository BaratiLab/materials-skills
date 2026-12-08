---
name: material-database-agent
description: Extracts materials measurements from research articles and figures: a PDF conversion server (Marker MCP), extraction prototypes and benchmark studies on MeltpoolNet, refractory HEA/CCA and P3HT OFET data. Use when the user wants to build a materials dataset from papers. This skill points to the published tool at https://github.com/BaratiLab/Material-Database-Agent; it does not reimplement it.
---

# material-database-agent

Extracts materials measurements from research articles and figures: a PDF conversion server (Marker MCP), extraction prototypes and benchmark studies on MeltpoolNet, refractory HEA/CCA and P3HT OFET data.

## Source

- Code: <https://github.com/BaratiLab/Material-Database-Agent>
- Licence: MIT
- Paper: [Material Database Agent](https://github.com/BaratiLab/Material-Database-Agent)

## When to use

Use this when the user wants to build a materials dataset from papers.

## Setup (from the repository README)

Python 3.10+. The offline table analyses use the standard library.

## Run

```bash
python3 analysis/reproduce.py --output build/
```

For new papers, follow `docs/extraction.md` to configure the Marker MCP server and assign documents to extraction agents.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
