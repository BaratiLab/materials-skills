---
title: "Results and limits"
nav_order: 5
---

# Real results and limits

## Results on real inputs

Everything below was produced by the skills' own commands, grouped as in [What's inside](../README.md#whats-inside). `experiments/*.sh` chains the commands ([how to re-run](../experiments/README.md)), and the outputs are in `docs/results/`. What these results do not show is listed under [What these skills do not do](#what-these-skills-do-not-do).

| Area | Check | Result |
|---|---|---|
| Crystals | Matbench `expt_gap` (4604 compounds), mean-baseline MAE | 1.143 eV, matching the published dummy baseline (1.144) |
| Crystals | Random forest on composition features, random 5-fold, `expt_gap` | MAE 0.436 eV; the same split on `steels` (312 alloys): 97.1 MPa |
| Crystals | Same forest, split by chemical system, `expt_gap` | MAE 0.465 eV (5-fold) and 0.532 eV on one held-out set, k-NN 0.630; the forest wins by a paired-bootstrap interval of [-0.153, -0.046] eV |
| Crystals | `steels` split by chemical system | only 12 systems exist; the forest's MAE rises from 97 to 129 MPa and k-NN is barely better than the mean (216 against 221 MPa) |
| Crystals | 21 cubic crystals relaxed from a 5% too-large start | MACE-MP-0 lattice constants 0.98% too large on average (18 of 21 above experiment); EMT on 7 fcc metals 0.67% mean absolute error |
| Crystals | Hull check, five Cu-Au phases with EMT energies (fcc Cu, fcc Au, B2 CuAu and two fluorite-type compositions) | B2 CuAu has a formation energy of -0.002 eV/atom and sits on the hull; CuAu2 and Cu2Au are 0.26 and 0.39 eV/atom above it (CuAu2 splits into Au and CuAu). The real Cu-Au ground state (L1_0) is not among the prototypes, so this shows the method and the completeness caveat, not that CuAu is stable |
| Crystals | Crystal flow, 23 cubic binaries | 23 -> 23 -> 23 -> 4 survive a gap >= 3 eV gate; for the 8 held-out compounds with measured gaps the forest underestimates all 8 (MAE 4.5 eV against a 7.3 eV mean baseline, Spearman 0.83) |
| Alloys and processing | 792 equimolar alloys from 11 elements | 84 pass the fcc rule, 451 the bcc rule, 610 the size-mismatch rule alone; the Cantor alloy has VEC 8.0 and delta 1.12% |
| Alloys and processing | The 610 single-solid-solution alloys ranked on mixing entropy against size mismatch, then a batch of five | the Pareto front holds 2 alloys (CrFeMnCu, CoCrFeMnCu); the five-element alloys tie on entropy (1.609 R), and the diversity filter skips 10 near-copies to pick five different ones |
| Alloys and processing | Process maps, 49 settings each (100-400 W, 400-1600 mm/s) | conduction mode in 5 settings for 316L, 17-4PH and Ti-6Al-4V, 3 for IN718, 18 for AlSi10Mg with the table's absorptivity |
| Catalysts | CO on eight fcc(111) metals | EMT ranks Ni > Pt > Pd > Cu > Ag > Au; MACE-MP-0 gives -0.06 eV on Ni and -2.09 eV on Pd. The two rankings are uncorrelated (Spearman 0.03) |
| Catalysts | Catalyst-Agent's ORR log re-screened (227 unmodified facets, 80 oxides) | 19 materials pass the 0.9-1.1 eV *OH window, all of them in the agent's own success list; the agent's 7 other successes reach the window only after strain or doping |
| Catalysts | Catalyst-Agent's CO2RR log re-screened (46 surfaces, 13 intermetallics, unmodified and modified) | 45 of 46 PASS/FAIL verdicts agree. The exception, In3Y run 3, passes in the log without a stated formation energy; the screen fails a row with a missing descriptor by design |
| Catalysts | EMT adsorption table: CO, H, O, N and C on fcc(111), (100) and (110) of seven metals | 280 relaxed minima in one table (`docs/results/adsorption_table.csv`), the input of the `adsorption-energy-ml` tutorial; EMT energies, no DFT or experimental reference |
| Porous and ions | MOF-5, three experimental CIFs (COD) | 424 atoms, density 0.59 g/cm3, void fraction 0.81, largest cavity 15.1 A, pore-limiting diameter 7.9 A, identical at three grid spacings |
| Porous and ions | Poisson-Boltzmann, 0.5 M in a 3 nm slit at -0.05 C/m2 | wall potential -29.39 mV against -29.35 mV from Gouy-Chapman for a single wall; Debye length 0.43 nm, so the double layers barely overlap |
| Trust | PBE and revPBE exchange against exact constraints | both recover the uniform gas and mu = 0.21951; PBE stays below the Lieb-Oxford bound (max Fx 1.776 at s = 10), revPBE crosses 1.804 at s = 3.22 |
| Trust | SPC/E water, 512 molecules in LAMMPS, 298.15 K and 1 bar, scored against experiment | density 0.997 g/cm3 (+0.03 %) and compressibility -6.5 % pass; thermal expansion +89 % fails (seven volumes from one short run each); diffusion 2.66e-9 m2/s after the finite-size correction (experiment 2.30e-9) is computed but not graded; one run, so the only error bar is the density's block error |
| Trust | Solid argon (Lennard-Jones, 60 K) in LAMMPS, Green-Kubo against Mueller-Plathe NEMD | Green-Kubo 0.252 W/m K (four independent 1.6 ns runs, 0.240 to 0.277, standard error 0.008); NEMD 0.31 to 0.50 W/m K for boxes of 6.4 to 19 nm, extrapolating to 0.64 W/m K (R2 0.95, four lengths): the two methods disagree and the system is small, so this exercises the analysis and does not give a converged value |
| Trust | Kremer-Grest bead-spring melt (30 chains of 50 beads) cooled in LAMMPS, three seeds | the equilibration gate passes in all three; the hinge fit puts Tg at T* = 0.40 in every seed (grid step 0.025, so the seed spread is below the grid resolution), a coarse-grained polymer, not comparable with experiment |
| Trust | Single-site water model c34, published fresh-run values | density and compressibility pass (-0.2 %, -2.0 %), thermal expansion fails (-47 %); the repository claims no diffusion result, so none is graded |
| Trust | Cahn-Hilliard quench, 192 x 192 to t = 1000 | mass conserved exactly, area fraction 0.500; coarsening exponent 0.26 over the last 60 % of the run, still approaching the asymptotic 1/3 |

<p align="center"><img src="img/fig_catalyst.png" alt="Histogram of 227 *OH adsorption energies from Catalyst-Agent's ORR log with the 0.9 to 1.1 eV window" width="49%"> <img src="img/fig_water.png" alt="Single-site water model c34: density and compressibility within tolerance, thermal expansion 47 percent low" width="49%"></p>

## What these skills do not do

- These skills do not reproduce the papers' trained models or benchmark numbers. Each SKILL.md says which part is the paper's and which part is the script.
- Screening rules (VEC, size mismatch, keyhole number, lack-of-fusion index, hydrated-ion sieving) are necessary conditions or locating aids. None replaces an experiment or a first-principles calculation.
- No DFT or experiment was run for the results above. The adsorption energies are therefore unvalidated, and EMT and MACE-MP-0 disagree on them. The process windows come from an analytic model with table properties, so they are screening aids, not predictions of a build. Composition-only models cannot extrapolate to chemistries absent from their training data; the held-out halides in the crystal flow show this.
- `phase-stability` judges a candidate only against the phases you supply: a missing competing phase makes it look more stable than it is, and stability against decomposition is not synthesizability. `candidate-selection` is a transparent heuristic for choosing a batch, not Bayesian optimisation, and its exploration term is only as good as the calibration of the uncertainty you give it.
- Energies from different calculators are never comparable; every relaxation and adsorption output names its calculator.
- The reading list holds only papers whose titles and authors were checked against the arXiv listing. Check a paper's page before citing details from it.
- Every number a SKILL.md attributes to a paper (accuracies, counts, conductivities, descriptor windows) was checked against the paper's arXiv abstract or its public repository; GitHub links point to public repositories.
- Tutorials run on real outputs: this repository's experiments, public datasets downloaded at run time (Matbench, the TransPolymer data) or simulations the experiment scripts run (ASE, LAMMPS). The few files kept in [`docs/tutorials/data/README.md`](tutorials/data/README.md) are labelled: idealised prototype structures built here, and published values copied from the lab's repositories with their source. The published experiment inputs and their sources are in [`experiments/data/README.md`](../experiments/data/README.md). Unit tests use small synthetic fixtures to test plumbing, not chemistry. `tests/test_provenance.py` fails if a tutorial input is unclassified or synthetic.
- `adsorption-energy-ml` writes a simplified first-shell version of CatBERTa's text; to run CatBERTa's released checkpoints, generate text with its own code.

[← Back to the README](../README.md)
