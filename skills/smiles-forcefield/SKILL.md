---
name: smiles-forcefield
description: Backend and website that take SMILES and generate GROMACS, LAMMPS and NAMD-compatible force-field packages using OpenFF Sage 2.2.1 with AmberTools AM1-BCC charges. The README reports native GROMACS and LAMMPS energies and forces checked against OpenMM. Use when the user needs MD input files for a small molecule from its SMILES. This skill points to the published tool at https://github.com/BaratiLab/smiles-forcefield; it does not reimplement it.
---

# smiles-forcefield

Backend and website that take SMILES and generate GROMACS, LAMMPS and NAMD-compatible force-field packages using OpenFF Sage 2.2.1 with AmberTools AM1-BCC charges. The README reports native GROMACS and LAMMPS energies and forces checked against OpenMM.

## Source

- Code: <https://github.com/BaratiLab/smiles-forcefield>
- Licence: MIT
- Paper: [SMILES Forcefield](https://github.com/BaratiLab/smiles-forcefield)

## When to use

Use this when the user needs MD input files for a small molecule from its SMILES.

## Setup (from the repository README)

```bash
micromamba create -f environment.yml
micromamba activate smiles-forcefield
pip install --no-deps -e .
export SMILES_DATA_DIR="$PWD/data"
export MPLCONFIGDIR="$PWD/mpl-cache"
export OMP_NUM_THREADS=1
```

## Run

```bash
uvicorn smiles_service.api:app --host 127.0.0.1 --port 8000
python -m smiles_service.worker   # second terminal, same environment
```

Website at http://127.0.0.1:8000 and API docs at http://127.0.0.1:8000/docs.

## Caveats

- No LLM or QM refinement is used in this baseline.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
