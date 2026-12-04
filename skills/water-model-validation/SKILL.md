---
name: water-model-validation
description: Validate a water model (coarse-grained, single-site, fixed-charge or machine-learned) against experiment at 298 K. Density with block error, compressibility from fluctuations or a pressure scan, thermal expansion from a temperature scan, diffusion with the Yeh-Hummer finite-size correction, heat of vaporization, and a scored comparison against IAPWS-level references. Use after LAMMPS/GROMACS water runs or when an agent proposes a new potential. Standard library.
---

# Water model validation

The lab's agentic water work (a single-site water model found by an agent swarm with symbolic regression, BaratiLab/Single-Site-Water-AI-Agents)
fits a potential on some properties and must show it holds on others and on fresh runs. Its frozen candidate c34 reproduced density (0.9954 vs 0.99705 g/cm3) and compressibility (4.435 vs 4.525 x 10^-5/bar) on fresh runs,
while thermal expansion came out about half the experimental value (1.366 vs 2.573 x 10^-4/K); the repository claims no diffusion or phase result and calls the model unqualified for general use. This skill computes the standard properties from simulation output and grades them against experiment, so one good number is not mistaken for a good model.

## Workflow
1. `python scripts/water.py reference` lists experimental values at 298.15 K, 1 bar (density 0.99705 g/cm3, compressibility 4.525e-5 /bar, expansion 2.572e-4 /K, D 2.299e-9 m2/s, dHvap 43.99 kJ/mol, dielectric 78.4, viscosity 0.890 mPa s, TMD 277.13 K) with sources.
2. **Density.** `density npt.csv --volume vol --molecules 512` (block error over five blocks).
3. **Compressibility.** `compress npt.csv --volume vol --temp 298.15` from volume fluctuations, or `compress-pv eos.csv --volume vol --pressure p_bar` from short runs at several pressures. Use both when you can.
4. **Expansion.** `expansion eos.csv --volume vol --temp T` with at least four temperatures (quadratic fit, since water's expansion changes quickly with T).
5. **Diffusion.** `diffusion msd.csv --time t_ps --msd msd_A2 --box 25 --fit 10 50` fits the diffusive MSD region and adds the Yeh-Hummer correction for the cubic box (pass the model's viscosity if known).
6. **Heat of vaporization.** `hvap --e-liq <potential energy per molecule, liquid> --e-gas <gas>` (kJ/mol); single-site and coarse-grained models need care because their gas phase is not a molecule.
7. **Score.** Put the values in JSON with the reference keys and run `compare results.json`; adjust tolerances with `--tol density_g_cm3=0.005` and say which were fitted and which are held-out.

## Checks and limits
- A property used in fitting is not validation. Report fitted and held-out properties separately, and validate on fresh trajectories with new seeds.
- Fluctuation formulas need long, well-equilibrated NPT runs with a barostat that samples the right ensemble.
- Diffusion in a periodic box is too low by an amount that scales as 1/L; always correct or quote the box size.
- Coarse-grained (single-site) models lack orientational structure: dielectric constant and hydrogen-bond statistics are undefined or not comparable.
- RDF comparison needs an experimental g(r) file (e.g. X-ray data of Skinner et al. 2013) that you supply; `mlff-md-stability rdf` compares two trajectories.

## Output format
```
Model, simulation settings (N, box, T, P, thermostat/barostat, run lengths, seeds)
Table: property, model value with error, experiment, relative error, tolerance, pass; fitted or held-out
Overall verdict and the weakest property
```
