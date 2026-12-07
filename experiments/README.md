# Experiments

Each script runs the skills' own commands on real inputs and writes JSON, CSV or text into `docs/results/`. Nothing is computed by a one-off script; the only glue is `tools/summarize_*.py`, which tabulates the skills' JSON next to the experimental reference values.

| Script | What it runs | Needs | Time |
|---|---|---|---|
| `01_data_and_baselines.sh` | Matbench `expt_gap` and `steels`: audit, then mean, k-NN, ridge and forest baselines under random and chemical-system splits, plus a paired bootstrap | numpy, scikit-learn, matminer | 1 min |
| `02_relax_vs_experiment.sh` | 21 cubic crystals relaxed with EMT (7 metals) and MACE-MP-0 against experimental lattice constants | ase, mace-torch | 1 min |
| `03_co_adsorption.sh` | CO on eight fcc(111) surfaces, six sites each, EMT and MACE-MP-0 | ase, mace-torch | 15 min |
| `04_mof_and_membrane.sh` | MOF-5 pores from three COD CIFs at three grid spacings; graphene pores and ion sieving | numpy, scipy | seconds |
| `05_alloy_and_am.sh` | 792-alloy screen and five process windows | none | seconds |
| `06_pipeline_crystal_project.sh` | One project through the crystal flow: build, validate, relax with MACE-MP-0, predict gaps with a held-out forest, gate, report | all of the above | 1 min |
| `07_generator_eval.sh` | Score the alloy enumeration as a generator against the Matbench `steels` table (downloaded with `materials-data fetch`) | numpy, matminer, internet | seconds |
| `08_published_values.sh` | Catalyst-Agent's ORR and CO2RR logs re-screened and compared verdict by verdict; the single-site water model c34 graded; PBE and revPBE against exact constraints. Inputs and their sources are in `data/` | none | seconds |
| `09_physics_checks.sh` | A 192 x 192 Cahn-Hilliard quench and its coarsening exponent; a nonlinear Poisson-Boltzmann profile in a charged 3 nm slit against Gouy-Chapman | numpy | 15 s |
| `10_stability_and_selection.sh` | B2 CuAu against fcc Cu and Au with EMT energies (formation energy and hull); the alloy screen ranked on entropy against size mismatch and a diverse batch of five | ase, numpy | seconds |

```bash
PY=/path/to/python bash experiments/01_data_and_baselines.sh      # set W=/some/dir to keep intermediates (created if missing)
```

Re-running overwrites the files in `docs/results/`. Scripts 02, 03, 04 and 06 finish with `tools/scrub_paths.py`, so the recorded JSON never names the machine's working directory.

Experimental lattice constants in `tools/summarize_relax.py` are standard room-temperature values for the conventional cubic cell. The CO experiments carry no DFT or experimental reference; read the results with that in mind: the README's real-results table states what each one does and does not show.
