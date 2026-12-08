---
name: polyjarvis
description: All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. Code owns every simulation file and gate; a language model makes a few bounded decisions, and the pipeline also runs with no model. Use when the user wants polymer density, Tg or bulk modulus from MD. This skill points to the published tool at https://github.com/arz-2/PolyJarvis; it does not reimplement it.
---

# polyjarvis

All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. Code owns every simulation file and gate; a language model makes a few bounded decisions, and the pipeline also runs with no model.

## Source

- Code: <https://github.com/arz-2/PolyJarvis>
- Licence: MIT
- Paper: [Zhao, Chandrasekhar, Barati Farimani, arXiv:2604.02537](https://arxiv.org/abs/2604.02537)

## When to use

Use this when the user wants polymer density, Tg or bulk modulus from MD.

## Setup (from the repository README)

Python 3.11 and uv. No GPU, LAMMPS or API key are needed for the test suite and plan replay:
```bash
git clone https://github.com/arz-2/PolyJarvis && cd PolyJarvis
uv sync --locked
export POLYJARVIS_MOL_PYTHON="$PWD/.venv/bin/python"
```

## Run

```bash
uv run pytest
```

Real runs need EMC, LAMMPS and RadonPy and a GPU workstation. `orchestration/scripts/scientific_control.py` replays a captured plan without submitting anything. See `docs/architecture.md` for what a model may decide.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
