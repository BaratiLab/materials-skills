---
name: thermal-transport-md
description: Turn MD output into thermal conductivity and interface conductance with the units right. Green-Kubo from LAMMPS heat flux with a reported plateau, NEMD conductivity from a temperature profile, thermal boundary conductance from the interface temperature jump, and 1/L size extrapolation. Use for 2D materials (MoS2, graphene), substrates and interfaces, or any LAMMPS/GPUMD thermal run. Standard library.
---

# Thermal transport from MD

The lab's MoS2 work with Eric Pop's group computed lattice thermal conductivity with equilibrium (Green-Kubo), non-equilibrium and homogeneous non-equilibrium MD and compared
potentials (Xu et al., arXiv 1811.07336, which found REBO most reasonable among the potentials tested); showed that a SiO2 substrate cuts monolayer MoS2 conductivity from ~117 to ~31 W/m K and encasing to
~22 W/m K (Gabourie et al., arXiv 2007.05032); and computed MoS2/SiO2 and MoS2/AlN boundary conductance, below ~20 MW/m2 K (Suryavanshi et al., arXiv 1901.02447).
The numbers in such studies hinge on post-processing: correlation length, plateau, fit window, flux and thickness conventions. This skill does that post-processing and reports the choices.

## Workflow
1. **Pick the method** and keep it fixed when comparing potentials or substrates: Green-Kubo (small cell, long runs, several seeds), NEMD (long cell, size effects), or both as a cross-check, as in the MoS2 study.
2. **Green-Kubo.** Write the `compute heat/flux` vector (eV A/ps in metal units) every sample to CSV (`Jx,Jy,Jz`) and run
   `python scripts/thermal.py green-kubo flux.csv --dt-ps 0.01 --volume 12000 --temp 300 --dir xy --corr-ps 20 --plateau 5 15`. Volume = area x the stated thickness for 2D sheets (6.15 A per MoS2 layer is common).
   Check `plateau_flat`; average independent runs.
3. **NEMD.** Average the steady-state temperature profile into `x_A,T_K`, then `nemd profile.csv --power-eV-ps 0.5 --area 120 --fit 0.2 0.8`. Use `--two-sided` when heat leaves through two cold baths (periodic setup).
   Shrink the fit window and check kappa does not move; run several lengths and `size sizes.csv` to extrapolate 1/kappa against 1/L.
4. **Interfaces.** With the interface at x, `tbc profile.csv --interface 50 --left 20 45 --right 55 80 --power-eV-ps 0.2 --area 120` fits each side, takes the jump at the interface and gives G (MW/m2 K) and R.
5. Record kappa or G with the method, potential, temperature, size and thickness convention (`materials-pipeline record`).

## Checks and limits
- Empirical potentials disagree by factors of several for MoS2; name the potential and compare to experiment where you can.
- Classical MD has no quantum phonon occupation; below the Debye temperature it overestimates heat capacity effects. Say so for low-temperature results.
- Green-Kubo error is large and the plateau is a choice; report the window and spread.
- NEMD conductivity depends on length until the cell exceeds the phonon mean free paths; quote the extrapolated value with the lengths used.
- Unit traps: LAMMPS heat flux is not divided by volume; NEMD power from `fix ehex`/`langevin` tallies must be converted to a flux through the cross-section.

## Output format
```
System, potential, T, cell size, thickness convention, method and settings
kappa (W/m K) or G (MW/m2 K) with spread over runs; plateau or fit window; size extrapolation
Comparison with experiment or literature; limits that apply
```
