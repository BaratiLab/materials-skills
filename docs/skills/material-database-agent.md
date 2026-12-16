---
title: material-database-agent
parent: Skills
nav_order: 19
---

# material-database-agent

Extracts materials measurements from research articles and figures: a PDF conversion server (Marker MCP), extraction prototypes and benchmark studies on MeltpoolNet, refractory HEA/CCA and P3HT OFET data.

| Field | Value |
|---|---|
| Code | [BaratiLab/Material-Database-Agent](https://github.com/BaratiLab/Material-Database-Agent) |
| Pinned commit | `7bed8b28e670` on `main` |
| License | MIT |
| Paper | [Material Database Agent: a multimodal agentic framework for scientific literature mining, arXiv (2026)](https://doi.org/10.48550/arxiv.2605.04278) |
| Group | Data and literature |
| README read | 2026-12-08 |

## When to use

Use this when the user wants to build a materials dataset from papers.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "There is a folder of 300 PDFs on high-entropy alloys; I want a clean table of strengths and temperatures."
- "Extract measurements from a stack of research papers into a materials dataset."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 27 MB of files) into `~/.cache/materials-skills/material-database-agent` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Setup

Python 3.10+. The offline table analyses use the standard library.

## Usage

```bash
python3 analysis/reproduce.py --output build/
```

For new papers, follow `docs/extraction.md` to configure the Marker MCP server and assign documents to extraction agents.

## Smallest run

**Light check, not the tool's main run.** An offline reproduction of the published tables from the stored predictions. It does not extract data from new papers.

The README's reproduction step runs offline with Python 3.10 or later and the standard library, on the data in the repository:

```bash
python3 analysis/reproduce.py --output build/
```

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/BaratiLab/Material-Database-Agent#readme) if it differs. Skill source: [`skills/material-database-agent/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/material-database-agent/SKILL.md).
