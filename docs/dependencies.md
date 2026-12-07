---
title: "Dependencies"
nav_order: 6
---

# Dependencies

| Needs | Skills |
|---|---|
| nothing (standard library) | `materials-pipeline`, `phase-stability`, `candidate-selection`, `alloy-design`, `additive-manufacturing`, `simulation-input-lint`, `materials-data` (formula parsing only), `catalyst-screening` (all but `modify`), `polymer-md`, `thermal-transport-md`, `water-model-validation`, `xc-functional-check` |
| `numpy` | `crystal-structure-tools`, `crystal-property-ml`, `materials-eval`, `membrane-nanopore`, `adsorption-energy-ml` (text and splits need nothing), `ion-nanoconfinement`, `phase-field`, `mlff-md-stability` |
| `numpy`, `scipy` | `mof-design` |
| `scipy` (optional) | `mlip-relaxation eos`: without it a cubic fit gives the volume and bulk modulus B0 but not B0' |
| `ase` (+ `mace-torch` for the machine-learned potential) | `mlip-relaxation`, `catalyst-adsorption`, `crystal-augmentation`, `crystal-text`; `catalyst-screening modify`, `adsorption-energy-ml text`, `mlff-md-stability` trajectories and `smoothness` |
| `scikit-learn` | random forest and gradient boosting in `crystal-property-ml` (optional) |
| `rdkit` | `polymer-design`, `polymer-property-ml` (tokenizer and sequences need nothing; baselines also need `numpy`), `ionic-liquid-co2` (baselines also need `numpy`) |
| `lammps`, `mpich` (`pip install lammps mpich`) | only the experiments and tutorials that simulate: `thermal-transport-md`, `water-model-validation`, `polymer-md` and the cutoff series in `simulation-input-lint`. The skills' scripts read the simulation output and do not import LAMMPS |
| `matminer` | `materials-data fetch` (optional) |
| `spglib` | `crystal-structure-tools symmetry`, `crystal-text` space groups (optional) |
| `pypdf`, `rank_bm25`; optional `sentence-transformers` | `materials-literature-rag` |

Tests that need a missing package print `SKIP` and exit 0, so the stdlib skills can be checked anywhere. A command that needs a missing package exits with a one-line message naming it. On macOS, numpy 2.0.2 prints spurious `divide by zero encountered in matmul` warnings even for a plain matrix product; the numbers `mof-design` reports are unaffected, and a different numpy version avoids the noise.
`tools/make_elements.py` regenerates the element table in `references/` from pymatgen; the shipped copies need nothing.

[← Back to the README](../README.md)
