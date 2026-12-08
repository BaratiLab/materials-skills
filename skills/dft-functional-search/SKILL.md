---
name: dft-functional-search
description: Reproduction package for agent-guided discovery of DFT exchange-correlation functionals: MGCDB84 fixed-density screening, frozen-functional evaluation on MGCDB84 and GSCDB, and the prompts, MCP servers and coordinator workflow for a new agent search. Use when the user wants to reproduce the reported functional metrics or run a new agentic functional search. This skill points to the published tool at https://github.com/BaratiLab/DFT_functional_agentic_searcher; it does not reimplement it.
---

# dft-functional-search

Reproduction package for agent-guided discovery of DFT exchange-correlation functionals: MGCDB84 fixed-density screening, frozen-functional evaluation on MGCDB84 and GSCDB, and the prompts, MCP servers and coordinator workflow for a new agent search.

## Source

- Code: <https://github.com/BaratiLab/DFT_functional_agentic_searcher>
- Licence: MIT
- Paper: [Chandrasekhar, Barati Farimani, arXiv:2611.13329](https://arxiv.org/abs/2611.13329)

## When to use

Use this when the user wants to reproduce the reported functional metrics or run a new agentic functional search.

## Setup (from the repository README)

Recorded environment: Linux, Python 3.12, PySCF, GPU4PySCF, CuPy, CUDA PyTorch, MCP. From the repository root:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-gpu.txt
```

## Run

```bash
python tools/verify.py    # recompute reported metrics from saved energies, CPU only
```

Three tasks, per the README: recompute metrics from saved energies; recompute molecular energies (needs external geometries and a GPU); run a new agent search (see `AGENT_WORKFLOW.md`). Every functional `.py` has a paired `.params.json`; use both.

## Caveats

- Large density and cache files and the proprietary agent models are not distributed.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
