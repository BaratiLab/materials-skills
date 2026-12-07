# Tutorial inputs: where each one comes from

Every file here is an input for a tutorial. Nothing in this folder was computed by a lab simulation or measured. The **kind** column says what each directory holds; `tests/test_provenance.py` fails if a directory is missing from this table or if a tutorial for a **synthetic** directory does not say so in its opening lines.

| Directory | Kind | What it is |
|---|---|---|
| `adsorption-energy-ml/` | synthetic | 840 rows of adsorption "energies" generated from a formula (site electronegativity, coordination, adsorbate) on real A3B alloy names, so the importance ranking has a known answer. The energies are not DFT and not from CatBERTa. `preds.csv` adds a made-up per-bulk offset. |
| `catalyst-screening/` | published | CO*, H* and formation energies of four A3B intermetallics, copied from `CO2RR.txt` in BaratiLab/Catalyst_agent (UMA energies, not DFT). |
| `crystal-augmentation/` | built by this repo | NaCl, Si and GaAs built with `ase` at textbook lattice constants. They are idealised prototype structures, not database entries. |
| `crystal-text/` | built by this repo, textbook labels | The same three structures. `gaps.csv` holds rounded room-temperature band gaps from textbooks (GaAs 1.42, Si 1.12, NaCl about 8.5 eV); they are not from a dataset and not a source for citation. |
| `ion-nanoconfinement/` | synthetic | 56,000 ion positions drawn around contact peaks 4 A from each wall of a 3 nm channel. Not from MD. |
| `ionic-liquid-co2/` | synthetic | 30 real ion pairs with made-up CO2 solubilities (acetate and fluorinated anions raise uptake by construction). |
| `mlff-md-stability/` | synthetic | Two made-up NVE trajectories of a water molecule, one of which stretches a bond after 250 frames. |
| `phase-stability/` | synthetic | Ten made-up energies for a Cu-Zn and a Li-Fe-O system, chosen so each energy above the hull can be checked on paper. Not real energies. (Part A of that tutorial uses the real EMT Cu-Au table in `docs/results/stability/`.) |
| `polymer-md/` | synthetic | A cooling scan and thermo log with a known glass transition, in the style of atactic polystyrene. Not from LAMMPS. |
| `polymer-property-ml/` | synthetic | Real repeat-unit SMILES with a target that is a known function of the structure. |
| `simulation-input-lint/` | synthetic | A VASP INCAR, POSCAR, KPOINTS and a LAMMPS script written to contain known mistakes, and a made-up cutoff-convergence series with its plateau at 450 eV. |
| `thermal-transport-md/` | synthetic | Temperature profiles with known slopes and a 20 K interface jump, and made-up conductivity-versus-size values. |
| `water-model-validation/` | synthetic, except `results.json` | `npt.csv`, `eos.csv` and `msd.csv` are made-up series for a 512-molecule box. `results.json` holds published fresh-run values of candidate c34 from the Single-Site-Water-AI-Agents README. |
| `xc-functional-check/` | synthetic | A made-up benchmark table for two datasets, in kcal/mol, with invented wB97M-V and candidate columns. |

Published inputs for the experiments live in [`experiments/data/`](../../../experiments/data/README.md).
