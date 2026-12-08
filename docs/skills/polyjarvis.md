---
title: polyjarvis
parent: Skills
nav_order: 11
---

# polyjarvis

All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. Code owns every simulation file and gate; a language model makes a few bounded decisions, and the pipeline also runs with no model.

| Field | Value |
|---|---|
| Code | [arz-2/PolyJarvis](https://github.com/arz-2/PolyJarvis) |
| Pinned commit | `c9fbfcccf617` on `main` |
| License | MIT |
| Paper | [Zhao, Chandrasekhar, Barati Farimani, arXiv:2604.02537](https://arxiv.org/abs/2604.02537) |
| Group | Polymers |
| README read | 2026-12-08 |

## When to use

Use this when the user wants polymer density, Tg or bulk modulus from MD.

## Get the tool

The skill includes a script that clones the authors' repository and checks out the pinned commit. It installs no packages. 

```bash
sh scripts/setup.sh
```

The tool is placed in `~/.cache/materials-skills/polyjarvis`; set `MATERIALS_SKILLS_HOME` to use another folder.

## Setup

Python 3.11 and uv. No GPU, LAMMPS or API key are needed for the test suite and plan replay:
```bash
git clone https://github.com/arz-2/PolyJarvis && cd PolyJarvis
uv sync --locked
export POLYJARVIS_MOL_PYTHON="$PWD/.venv/bin/python"
```

## Usage

```bash
uv run pytest
```

Real runs need EMC, LAMMPS and RadonPy and a GPU workstation. `orchestration/scripts/scientific_control.py` replays a captured plan without submitting anything. See `docs/architecture.md` for what a model may decide.

---

Commands are copied from the tool's README and were not executed by the maintainers of this repository. Follow the [README](https://github.com/arz-2/PolyJarvis#readme) if it differs. Skill source: [`skills/polyjarvis/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/polyjarvis/SKILL.md).
