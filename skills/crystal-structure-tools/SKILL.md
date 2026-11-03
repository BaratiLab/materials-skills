---
name: crystal-structure-tools
description: Parse formulas and CIF files, check a crystal structure for physical sanity (interatomic distances, charge balance, density, cell shape, occupancy), build common prototype structures (fcc, bcc, hcp, diamond, rock salt, CsCl, zinc blende, fluorite, perovskite, wurtzite) and compare two structures. Use before any relaxation or property prediction, to screen generated crystals, or whenever the user gives a formula or a CIF. Needs numpy; spglib is optional for space groups.
---

# Crystal structure tools

The base layer of the materials-design pipeline: every candidate crystal passes through here before it is relaxed
(`mlip-relaxation`), featurised (`crystal-property-ml`) or reported. It answers "is this a physically sensible structure?" with numbers,
not with an opinion.

## Workflow
1. **Formula first.** Parse the composition and check that it can be charge neutral.
   ```bash
   python scripts/crystal.py formula "Ca(OH)2" --charge
   ```
   Returns molar mass, atomic and mass fractions, and the oxidation-state assignments that balance (common states first;
   it says when only uncommon states work). Metallic and elemental compositions are reported as not charge-checked.
2. **Read the structure.** `python scripts/crystal.py parse structure.cif` expands the symmetry operations, merges duplicate sites and prints the
   cell, volume and sites. Cartesian-only CIFs and malformed loops are rejected with a message instead of guessed.
3. **Validate.** `python scripts/crystal.py validate structure.cif` exits 1 when a hard check fails:
   - nearest-neighbour distance under 0.6 x the sum of covalent radii (periodic images included),
   - no charge-neutral oxidation-state combination (ionic compositions only),
   - density outside 0.3-25 g/cm3, cell axis under 1.5 A, impossible cell angles.
   Softer findings (partial occupancies, extreme cell shape, balance only with uncommon states) are warnings.
4. **Build or compare.** `python scripts/crystal.py proto rocksalt Na Cl --a 5.64 --out nacl.cif` writes a P1 CIF;
   `compare a.cif b.cif` gives volume per atom and lattice differences (use it after relaxation).
   `python scripts/crystal.py symmetry s.cif` returns the space group when spglib is installed.
5. **Hand off.** Valid structures go to `mlip-relaxation` and `materials-pipeline` (`record --key id`). Invalid ones are dropped with the printed reason.

## Checks and limits
- The checks are necessary, not sufficient. A valid structure can still be unstable; stability needs energies (`mlip-relaxation`) and a
  reference convex hull.
- Charge balance uses a table of known oxidation states, so it passes many unphysical ionic compounds and cannot judge covalent or mixed-valence ones.
- Covalent radii for transition metals are approximate; the 0.6 threshold is deliberately loose so it only catches overlaps.
- Partial occupancy (disorder) is read but not resolved; the density and distances treat each site as written.
- Prototypes are the ideal high-symmetry cells with the lattice constant you supply; they are starting points, not predictions.

## Output format
```
Formula, molar mass, charge-balance result
Cell, volume per atom, density, shortest distance, space group (if available)
Hard failures (reasons) / warnings
Next skill
```

## References
- `references/elements.json`: element table used by every materials skill (Z, mass, electronegativity, radii, group, VEC, oxidation states), generated from pymatgen by `tools/make_elements.py`.
