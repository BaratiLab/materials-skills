# Tutorial inputs: where each one comes from

Most tutorials ship no input files: they run on outputs of this repository's own experiments (`docs/results/`), on public datasets downloaded when you run the commands (Matbench, the TransPolymer data), or on a simulation the tutorial's experiment script runs (ASE, LAMMPS). The few files in this folder are listed here. The **kind** column says what each directory holds; `tests/test_provenance.py` fails if a directory is missing from this table, if any is classified as synthetic, or if a tutorial for a built input does not say so in its opening lines.

| Directory | Kind | What it is |
|---|---|---|
| `catalyst-screening/` | published | CO*, H* and formation energies of four A3B intermetallics, copied from `CO2RR.txt` in BaratiLab/Catalyst_agent (UMA energies, not DFT). |
| `crystal-augmentation/` | built by this repo | NaCl, Si and GaAs built with `ase` at textbook lattice constants. They are idealised prototype structures, not database entries. |
| `water-model-validation/` | published | `results.json` holds fresh-run values of candidate c34 from the Single-Site-Water-AI-Agents README. |

Published inputs for the experiments live in [`experiments/data/`](../../../experiments/data/README.md).
