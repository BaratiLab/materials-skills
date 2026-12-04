---
name: ion-nanoconfinement
description: Analyze ions in charged nanochannels. Debye and Bjerrum lengths, nonlinear Poisson-Boltzmann potential and ion profiles in a charged slit (checked against Gouy-Chapman and electroneutrality), MD ion positions turned into concentration and probability profiles with wall-peak statistics, and divergence-based comparison of a surrogate's profile with MD. Use for electric double layers, nanofluidics, membranes and IonNet-style surrogates. numpy.
---

# Ions under nanoconfinement (IonNet)

IonNet (Cao, Wang, Lorsung, Barati Farimani, arXiv 2304.04896; code at zcao0420/IonNet) predicts ion concentration profiles in nanochannels from channel width, molarity and ion type,
treating the profile as a probability distribution over bins and replacing MD for new configurations; it outperformed XGBoost. In channels of a few nanometres, ion size and water layering
make continuum theory unreliable, which is why MD (or a surrogate trained on it) is needed. This skill gives the continuum reference, turns MD output into profiles the same way every time,
and compares profiles with distribution metrics.

## Workflow
1. **Scales first.** `python scripts/ions.py debye --conc 0.5` (Debye and Bjerrum lengths). If the channel is only a few Debye lengths wide, double layers overlap.
2. **Continuum reference.** `pb --conc 0.5 --sigma -0.05 --width 3 --out pb.csv` solves the nonlinear Poisson-Boltzmann equation in a slit with both walls at the given surface charge (C/m2) and reports wall and midplane potentials,
   the single-wall Gouy-Chapman value and the electroneutrality residual. Use it as a sanity bound, not as the answer, below ~2 nm.
3. **Profiles from MD.** Export ion coordinates across the channel (wall at 0) for all frames: `profile ions.csv --z z_A --width 30 --area 900 --frames 1000 --bin 0.2 --out prof.csv` gives molar
   concentration and probability per bin, the first peak's distance from the wall, its height over the mean and the depletion zone. Do one ion type per call.
4. **Compare a surrogate.** `compare md.csv pred.csv --col prob` reports MAE, KL and Jensen-Shannon divergence on identical bins. Hold out whole channel widths, concentrations or ion types to test generalisation, not frames of the same run.
5. Feed charge and width choices back to `membrane-nanopore` for flux and selectivity questions.

## Checks and limits
- PB neglects ion size, ion correlations (strong for multivalent ions), dielectric decrement and specific adsorption; deviations near the wall are expected and are the point of MD.
- MD profiles need enough frames for the bin size; check symmetry between the two walls as a convergence test.
- Fix the wall reference (atom centres vs the Gibbs dividing surface) and the bin width before comparing studies.
- A surrogate validated on frames from its own training runs proves nothing about new conditions.

## Output format
```
Electrolyte (ion, z, molarity), channel width, surface charge, model or force field
Debye length; PB wall and midplane potentials; MD profile statistics (peak position, height, depletion)
Surrogate vs MD: MAE, KL, JS per held-out condition
```
