---
name: polymer-md
description: Set up and audit all-atom MD of amorphous homopolymers (PolyJarvis). Sizes the cell for a target density, applies a drift and block-error convergence gate, fits Tg from a cooling scan with a hinge model and bootstrap interval, gets bulk modulus from NPT fluctuations or a P-V scan, and grades density, Tg and modulus against references. Use when planning or checking LAMMPS/GROMACS polymer runs. Standard library.
---

# Amorphous polymer MD (PolyJarvis)

PolyJarvis (Zhao, Chandrasekhar, Barati Farimani, arXiv 2604.02537) has a planning agent write a run plan that deterministic stages execute: EMC builds the amorphous cell, LAMMPS
equilibrates it under a convergence gate and computes density, glass transition and bulk modulus, and a recovery agent is consulted only on structured failures. On seven polymers
(PE, aPS, sPVC, PLLA, PEG, PEEK, PSU) 13 of 19 graded comparisons met the acceptance criteria. The lab's `smiles-forcefield` builds validated force-field packages from SMILES.
This skill is the deterministic arithmetic around such runs: how big the cell is, whether a run has converged, how Tg is extracted and how a result is graded.

## Workflow
1. **Validate the repeat unit** with `polymer-design check`; get the unit mass there.
2. **Size the cell.** `python scripts/polymd.py box --unit-mass 104.15 --units 40 --chains 10 --density 1.05 --build-density 0.3` gives the target edge, a loose build edge and whether
   the box is larger than twice a 12 A cutoff. Build loose, then compress and anneal.
3. **Gate equilibration.** Export thermo output to CSV; `converge thermo.csv --col density` passes only when the drift over the last half and the block-average error are both below 0.5 % of the mean.
   Do not start production or a cooling scan before it passes; record the gate result.
4. **Glass transition.** Cool stepwise (equilibrate at each T), then `tg cooling.csv --t T --y density` fits a continuous two-line model, scanning the break point, and bootstraps a 95 % interval.
   Check that the hinge beats a single line and that the rubbery slope is steeper than the glassy one.
5. **Bulk modulus.** `modulus npt.csv --volume vol --temp 300` (fluctuations, needs a long NPT run with a correct barostat) or `modulus pv.csv --volume vol --pressure press --p-unit atm` (scan).
6. **Grade.** `grade --polymer aPS --density 1.02 --tg 385` compares with the handbook table (`references`) at default tolerances of 5 % density, 30 K Tg and 30 % modulus. State the tolerances you used; modulus references must be given with their source.
7. Record values with `materials-pipeline record`.

## Checks and limits
- MD cooling rates are 10^9 to 10^11 K/s; simulated Tg is typically 10-30 K above DSC. Say so rather than tuning it away.
- Force field matters most: PolyJarvis's failures concentrated in PCFF systems (under-dense aPS and PEG, high Tg for stiff PLLA and PEEK backbones). Report the force field and charge model with every number.
- Replicates with independent seeds (PolyJarvis used three) give the spread; one run gives no error bar.
- The reference table holds handbook-level values; amorphous PE density and Tg are uncertain. Check a primary source before grading a publication.
- Chain length, tacticity and end groups change Tg; report them.

## Output format
```
System: polymer, force field, chains x units, atoms, cell edge, build protocol
Convergence gate: drift, block error, pass/fail
Tg with interval and slopes; density; bulk modulus with method
Grading table with tolerances; limits that apply
```
