---
name: polyjarvis
description: All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. Code owns every simulation file and gate; a language model makes a few bounded decisions, and the pipeline also runs with no model. Use when the user wants polymer density, Tg or bulk modulus from MD. Wraps the published tool at https://github.com/arz-2/PolyJarvis.
---

# polyjarvis

All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. Code owns every simulation file and gate; a language model makes a few bounded decisions, and the pipeline also runs with no model.

## Source

- Code: <https://github.com/arz-2/PolyJarvis>
- Licence: MIT
- Paper: [Zhao, Chandrasekhar, Barati Farimani, arXiv:2604.02537](https://arxiv.org/abs/2604.02537)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants polymer density, Tg or bulk modulus from MD.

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

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
