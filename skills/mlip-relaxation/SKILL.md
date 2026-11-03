---
name: mlip-relaxation
description: Relax a crystal structure and fit an equation of state with ASE using an empirical potential (EMT: Al Cu Ag Au Ni Pd Pt H C N O) or the universal machine-learned potential MACE-MP-0 (89 elements). Reports energy per atom, forces, pressure, volume change, convergence, and the bulk modulus from a Birch-Murnaghan fit. Use after crystal-structure-tools validates a candidate, to get a relaxed geometry and an energy for stability or adsorption work, and to check a potential against a known lattice constant. Needs ase; mace-torch and scipy optional.
---

# Relaxation and equation of state with interatomic potentials

The "relax" stage of the materials pipeline. DFT is too slow to screen hundreds of candidates; a machine-learned potential relaxes a structure in seconds, which is
the same reason the lab's work on distributed ML-potential inference (DistMLIP) and agent-driven adsorption searches (Adsorb-Agent) exists. This skill runs the potential and
refuses to hide its limits.

## Workflow
1. **Choose the calculator and say why.** `python scripts/relax.py calcs` shows what is installed.
   - `emt`: instant, only for Al Cu Ag Au Ni Pd Pt H C N O. Good for metals and teaching, poor for oxides and semiconductors.
   - `mace-mp` (or `mace-mp-medium`): MACE-MP-0, trained on Materials Project PBE data, covers most of the periodic table. It tends to soften bonds.
2. **Calibrate against something known** before using it: relax a structure with a measured lattice constant (Cu 3.615 A, NaCl 5.64 A, Si 5.431 A) and compare.
   ```bash
   python scripts/relax.py relax cu.cif --calc emt --out cu_relaxed.cif
   ```
3. **Relax the candidate.** Cell and positions relax together unless `--fixed-cell`. A `warning` appears if the force tolerance was not reached; do not use energies from a non-converged run.
   Use `--rattle 0.05` to break symmetry when you suspect the starting structure sits on a saddle point.
4. **Fit the equation of state** for a stiffness check or to find the equilibrium volume:
   ```bash
   python scripts/relax.py eos cu_relaxed.cif --calc emt          # V0, E0, bulk modulus B0 (GPa), B0'
   ```
   The warning "minimum lies outside the sampled volumes" means the structure was not at equilibrium; relax first.
5. **Hand off** `energy_per_atom_eV`, `volume_per_atom_A3` and `converged` to `materials-pipeline record`, and the relaxed CIF to `crystal-structure-tools validate` again.

## Checks and limits
- Energies from different calculators are not comparable. Compare energies only within one calculator, and for formation energies use elemental references relaxed with the same calculator.
- MACE-MP-0 follows PBE, so lattice constants run a little large (about 0.5-1%) and bulk moduli a little soft. EMT is parametrised for the listed metals only.
- Measured here: over 21 cubic crystals MACE-MP-0 gave lattice constants 0.98% too large on average (18 of 21 above experiment, worst +2.2% for Au and +2.1% for Ag); EMT on 7 fcc metals was 0.67% mean absolute error, MACE 1.16% on the same seven (`docs/results/relax_summary.csv`).
- A relaxed minimum is a local minimum. It says nothing about thermodynamic stability against competing phases.
- Magnetism, charged defects, surfaces with dipoles, and long-range dispersion are not handled correctly by these potentials.

## Output format
```
Calculator and why; structure; converged (yes/no, steps, fmax)
Table: energy/atom, volume/atom, max force, pressure before and after; lattice parameters
EOS: V0, B0, B0'; comparison with the reference value
```
