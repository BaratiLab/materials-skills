---
name: mof-design
description: Characterise a metal-organic framework from its CIF - formula, metal nodes, density, geometric void fraction, probe-accessible fraction, largest cavity diameter (LCD) and pore-limiting diameter (PLD) from a van der Waals grid, with symmetry expansion and a validity check. Use to screen MOFs or generated frameworks (MOFGPT, MOFormer-style predictors) for porosity and density before gas-adsorption modelling, and to sanity-check a generator's output. Needs numpy and scipy; the CIF reader comes from crystal-structure-tools.
---

# MOF geometry and porosity

The lab's MOF work (MOFormer for property prediction, MOFGPT for generative design, water diffusion in conductive MOFs) is judged on porosity and density as much as on
learned scores. This skill gives those numbers from a structure, deterministically, so a generated or predicted framework can be checked against its own geometry.

## Workflow
1. **Validate the CIF first** with `crystal-structure-tools` (`crystal.py validate`). The check expands symmetry, finds overlaps and does not charge-check hybrid frameworks.
2. **Compute porosity.**
   ```bash
   python scripts/mof.py analyze framework.cif --spacing 0.4 --probe 1.3
   python scripts/mof.py pores framework.cif --spacing 0.25          # only LCD and PLD, finer grid
   ```
   Output: formula, metals and counts, density, `void_fraction_geometric` (share of the cell outside every van der Waals sphere), the fraction a hard probe of the given radius can reach,
   `lcd_A`, `pld_A`, the grid and its error (one spacing), and a pore class.
3. **Cross-check against what you know.** For MOF-5 (COD 1516287) the skill returns density 0.594 g/cm3, LCD about 15.1 A, geometric void fraction about 0.81; the tests assert these.
   Compare your framework with a known neighbour before ranking it.
4. **Interpret for the application.** Gas storage wants high accessible fraction and LCD matched to the guest; separations want a PLD between the two molecular sizes.
   A PLD below the kinetic diameter of the guest means the pores are closed to it.
5. **Hand off** `density_g_cm3`, `lcd_A`, `pld_A`, `void_fraction_geometric` to `materials-pipeline record`; use `materials-eval` for generator validity and novelty.

## Checks and limits
- Pore sizes are geometric. They ignore framework flexibility, solvent left in the pores and guest-framework interaction; adsorption needs GCMC or experiment.
- The accessible fraction uses a hard-sphere probe, not the energy-based helium void fraction; do not compare the two.
- Disordered CIFs (partial occupancy) are refused: resolve the disorder, or the pore metrics are meaningless. Unknown elements use a 2.0 A radius and say so.
- Compare PLD with another code (Zeo++) before quoting it in a paper; the value depends on the radius table.
- Grid error is one spacing; reduce `--spacing` until LCD stops changing.

## Output format
```
Framework, formula, metals, density
Void fraction (geometric, probe-accessible), LCD, PLD, grid error
Validity of the structure; comparison with a known reference framework; applications the pores allow or exclude
```
