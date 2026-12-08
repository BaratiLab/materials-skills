---
name: water-symbolic-swarm
description: A neutral, local three-site water potential with analytic short-range, angular, orientational and embedding interactions, with a LAMMPS plugin example and the evidence behind the reported numbers. Use when the user wants this potential or to check its reported evidence. This skill points to the published tool at https://github.com/BaratiLab/Water-Symbolic-Swarm; it does not reimplement it.
---

# water-symbolic-swarm

A neutral, local three-site water potential with analytic short-range, angular, orientational and embedding interactions, with a LAMMPS plugin example and the evidence behind the reported numbers.

## Source

- Code: <https://github.com/BaratiLab/Water-Symbolic-Swarm>
- Licence: GPL-2.0
- Paper: [Water Symbolic Swarm (repository, manuscript and supplement)](https://github.com/BaratiLab/Water-Symbolic-Swarm)

## When to use

Use this when the user wants this potential or to check its reported evidence.

## Setup (from the repository README)

```bash
python -m pip install -r requirements.txt
```

## Run

```bash
python analysis/verify_evidence.py
python lammps/build_plugin.py
python lammps/run.py --candidate radial_pressure005
```

`verify_evidence.py` checks hashes and reported timings and does not run MD. The LAMMPS example is a short mechanics smoke test and needs a plugin-enabled LAMMPS.

## Caveats

- The README labels this a research prototype with provisional density uncertainty and unconfirmed interval containment. Raw trajectories and the original quantum datasets are not bundled.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
