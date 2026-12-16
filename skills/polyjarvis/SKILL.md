---
name: polyjarvis
description: "All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. Code owns every simulation file and gate; a language model makes a few bounded decisions, and the pipeline also runs with no model. Use when the user wants polymer density, Tg or bulk modulus from MD. Wraps the published tool at https://github.com/arz-2/PolyJarvis."
metadata:
  group: "Polymers"
  order: 15
  tagline: "All-atom MD of amorphous polymers: density, glass transition and bulk modulus"
  venue: "arXiv:2604.02537"
---

# polyjarvis

All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. Code owns every simulation file and gate; a language model makes a few bounded decisions, and the pipeline also runs with no model.

## Source

- Code: <https://github.com/arz-2/PolyJarvis>
- License: MIT
- Pinned commit: `c9fbfcccf617e59a89bda75bc4b166c6426ed4e8` on `main`
- Paper: [Zhao, Chandrasekhar, Barati Farimani, arXiv:2604.02537](https://arxiv.org/abs/2604.02537)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants polymer density, Tg or bulk modulus from MD.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Can you simulate how polypropylene turns glassy as it cools and tell me where it becomes rigid?"
- "Run all-atom MD on amorphous polystyrene and report density, Tg and bulk modulus."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 1886 MB of files) into `~/.cache/materials-skills/polyjarvis` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The tests and plan replay need no GPU. Real simulations need a GPU with LAMMPS. Not tested.

## Setup

Python 3.11 and uv. No GPU, LAMMPS or API key are needed for the test suite and plan replay:
```bash
uv sync --locked
export POLYJARVIS_MOL_PYTHON="$PWD/.venv/bin/python"
```

## Usage

```bash
uv run pytest
```

Real runs need EMC, LAMMPS and RadonPy and a GPU workstation. `orchestration/scripts/scientific_control.py` replays a captured plan without submitting anything. See `docs/architecture.md` for what a model may decide.

## Smallest run

**Light check, not the tool's main run.** A test suite and a plan replay. They check the installation and the planning logic; they do not run molecular dynamics, so no density, Tg or bulk modulus is produced.

The README's quickstart needs no GPU, no LAMMPS and no API key. After `uv sync --locked`, from the repository folder:

```bash
export POLYJARVIS_MOL_PYTHON="$PWD/.venv/bin/python"
uv run pytest
uv run python orchestration/scripts/scientific_control.py \
  --run-name PS_replay --goal 'density, Tg and bulk modulus at 300 K' \
  --smiles '*CC(*)c1ccccc1' --properties density,tg,bulk_modulus \
  --plan examples/pstr_run_plan.json --dry-run
```

The first command runs the test suite (tests that need EMC, LAMMPS or RadonPy are skipped by default). The second validates a captured plan and resolves each stage without submitting anything.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
