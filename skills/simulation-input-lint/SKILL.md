---
name: simulation-input-lint
description: Lint atomistic-simulation inputs before they run. Checks a VASP INCAR against its task (relax, static, MD, DOS) for contradictory or risky tags, a POSCAR for scale, overlaps and species, KPOINTS grid density per reciprocal angstrom, a LAMMPS input for command order, units, timestep and conflicting ensembles, and analyses a cutoff or k-point series for the first converged value. Use whenever an agent or a person writes DFT or MD inputs, before job submission, and to document convergence tests. Standard library only.
---

# Simulation input lint

Computational-materials agents (such as the modular LLM agents the lab built for DFT, MD and structure tasks, and the adsorption-search agents) spend most of their failures on inputs: a relaxation with
NSW = 0, a missing MAGMOM, `pair_coeff` before `pair_style`, a 5 fs step. This skill is the review an experienced user does before submitting, made executable.

## Workflow
1. **Lint each file the run needs.**
   ```bash
   python scripts/lint.py incar INCAR --task relax --enmax 400
   python scripts/lint.py poscar POSCAR
   python scripts/lint.py kpoints KPOINTS --poscar POSCAR [--metal]
   python scripts/lint.py lammps in.lammps
   ```
   Each prints JSON with `errors`, `warnings` and `notes` and exits 1 if there are errors. Do not submit with errors. Explain each warning to the user or fix it.
2. **State what the lint cannot know.** ENCUT is judged against typical values unless `--enmax` is given; pseudopotential choice, functional and magnetic ordering are not checked.
3. **Test convergence, not just settings.** Run a series (ENCUT, k-point density, slab layers, vacuum), save it as CSV and run
   `python scripts/lint.py convergence series.csv --x encut --y energy_per_atom --tol 0.001`. It returns the first point after which every value lies within the tolerance of the largest, and errors if the last two
   points still differ by more than the tolerance.
4. **Record** the converged settings in the pipeline ledger (`materials-pipeline record-all`) so every candidate shares them.
5. **After the run**, check the outputs for the same problems the inputs suggested (unconverged electronic loop, forces above the criterion, drifting temperature).

## Checks and limits
- Rules are heuristics from common practice. A warning is a prompt to look, not a proof of a mistake; an error means the input will fail or cannot do what the task needs.
- ENCUT, smearing and k-point advice are for ordinary metals and semiconductors; surfaces with vacuum need fewer k-points along the vacuum direction, magnetic and strongly correlated systems need care beyond a lint.
- The LAMMPS check reads commands in order and recognises the common forms; included scripts, variables and loops are not expanded.
- Convergence in total energy does not guarantee convergence of forces, stresses or differences between structures; test the quantity you will report.

## Output format
```
File, task, errors (must fix), warnings (explain), notes
Convergence table with first converged value and margin
Settings frozen for the project
```
