---
name: membrane-nanopore
description: Size and screen 2D-membrane nanopores for desalination, ion sieving and nanopore sensing. Builds graphene pores of a chosen size and reports effective diameter and opening area, tests which hydrated ions and water a pore of a given diameter passes by size, converts MD crossing counts into permeance (L m-2 h-1 bar-1) and salt rejection with block uncertainty, and converts flux units. Use for MoS2, graphene, MXene and 2D-MOF membrane studies, to plan an MD campaign, or to screen pores with a surrogate before simulation. Needs numpy.
---

# 2D-membrane nanopores

The lab's membrane work (graphene, MoS2, MXene, 2D-MOF and phosphorene pores for water desalination, and the same pores for DNA detection) rests on one geometric fact and one measurement:
whether a pore is the right size, and what an MD run says about flux and rejection. This skill does both, and writes down the limits.

## Workflow
1. **Decide the question.** Desalination: pore wider than water (2.65 A) and narrower than the hydrated ions (Na+ 7.2 A diameter, Cl- 6.6 A, Ca2+ 8.2 A by the table). Sensing: pore just wider than the analyte.
2. **Size the pore.**
   ```bash
   python scripts/membrane.py pore --size 4.0 --out pore.xyz          # graphene, carve radius in angstrom
   python scripts/membrane.py sieve --diameter 5.2 --ions Na+ Cl- K+ Ca2+
   ```
   `pore` reports the removed atoms, the effective diameter (largest sphere through the centre, vdW radii) and the opening area. `sieve` states which species pass by size and gives a verdict.
3. **Run the simulation** with your MD package (`simulation-input-lint` checks the input first). Count water and ion crossings per time window and write them to a CSV with columns `water,ion`.
4. **Analyse.**
   ```bash
   python scripts/membrane.py flux crossings.csv --area-nm2 4.2 --time-ns 20 --dp-bar 100 --c-feed 0.6
   ```
   Returns water crossings, permeance with a block standard deviation, flux per ns per nm2, permeate concentration and rejection. If you counted no ions the rejection reads 1.0 only because
   nothing crossed; say how long you ran and how many ions you expected.
5. **Hand off** pore diameter, permeance and rejection to `materials-pipeline record`; compare pores within one simulation setup.

## Checks and limits
- Size exclusion is necessary, not sufficient. Dehydration energy, pore chemistry (hydroxyl, nitrogen, fluorine edges), surface charge and applied pressure change rejection a lot.
- MD permeance is orders of magnitude above laboratory values (100-1000 bar, a perfect sheet, no support). Rank pores; do not quote the absolute number as a prediction.
- A few ion crossings are noise. Run until the block standard deviation is small compared with the permeance difference you want to claim.
- The ion table gives one hydrated radius per ion; sources differ by 5-10%. The skill prints the values it used.
- The `pore` builder makes circular-ish carved holes in graphene, not the passivated, functionalised or MoS2 pores of real work.

## Output format
```
Membrane, pore size method, effective diameter, area
Size-sieve verdict for the ions of interest
MD setup (pressure, area, time); permeance +/- block sd; rejection; caveat on absolute values
```

## References
- `references/ions.json`: bare and hydrated ionic radii and the water kinetic diameter.
