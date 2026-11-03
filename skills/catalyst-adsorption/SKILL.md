---
name: catalyst-adsorption
description: Find the most stable adsorption configuration of a small adsorbate (CO, H, O, N, C) on a metal surface. Builds fcc/bcc/hcp slabs, enumerates top, bridge and hollow sites (fcc vs hcp hollows labelled), relaxes the adsorbate at every site with EMT or MACE-MP, ranks by adsorption energy against gas-phase references, and writes a text description of the bonding environment for language models. Use for catalyst screening, d-band and scaling-relation checks, and to cross-check an adsorption-energy model (CatBERTa, multimodal adsorption learners, Adsorb-Agent). Needs ase; mlip-relaxation supplies MACE.
---

# Adsorption on metal surfaces

The catalysis arm of the lab (CatBERTa, the multimodal language-and-graph adsorption model, Adsorb-Agent) predicts or searches adsorption energies. This skill is the deterministic
part: it builds the surface, tries every distinct site, relaxes with a stated potential and returns a ranked, reproducible table. It is also where a learned adsorption model should
be checked, because it supplies a reference number from the same potential for any configuration.

## Workflow
1. **Build the slab** (4 layers is a minimum; the bottom two stay fixed).
   ```bash
   python scripts/adsorb.py slab Pt --facet fcc111 --size 3 3 4 --vacuum 10 --out pt111.cif
   python scripts/adsorb.py sites pt111.cif          # primitive-cell sites: top, bridge, fcc, hcp (hollow on fcc(100))
   ```
   Rectangular faces (fcc110, bcc110) report top and bridge only; add long-bridge and four-fold sites by hand if they matter.
2. **Pick the calculator** and calibrate it (`mlip-relaxation`). EMT is instant but qualitative: it favours hollows for CO on Pt, which differs from experiment (atop).
   MACE-MP-0 is slower, covers most metals and gives DFT-like trends, with the usual errors of a universal potential.
3. **Rank the sites.**
   ```bash
   python scripts/adsorb.py energy pt111.cif CO --calc mace-mp --out runs/CO     # PYTHONPATH not needed when both skills are installed
   ```
   The result lists unique minima (start site, the site it settled in, E_ads, height, nearest metal atoms) sorted by energy. A start site that slides into another site is reported at the final site.
   `E_ads = E(slab+ads) - E(slab) - E(gas reference)`; negative binds. References are CO(g), 1/2 H2, 1/2 O2, 1/2 N2 from the same calculator.
4. **Describe the winner for a language model or a dataset.** `python scripts/adsorb.py describe runs/CO/CO_bridge1.cif --adsorbate-atoms 2` returns a sentence naming the adsorbate,
   the slab composition and each adsorbate atom's metal neighbours with distances.
5. **Report with the checks below**, then record `E_ads_eV` and `final_site` per candidate surface with `materials-pipeline record`.

## Checks and limits
- Compare surfaces only within one calculator and one slab size. A 3x3 slab holds coverage at 1/9 ML; other coverages need other cells.
- Check convergence (`converged` and no `warning`), that the final site is not an artefact of the start site (compare the unique minima), and that the adsorbate did not desorb (`height_A`).
- Universal potentials and EMT are not DFT. Differences of a few tenths of an eV between sites are within the method error; do not call a site winner on less.
- Gas-phase O2 and the CO puzzle (GGA-DFT overbinds CO in hollows on Pt, Cu) make absolute O and CO energies the least reliable; trends across metals are more reliable.
- Measured here, not assumed: across six metals the EMT and MACE-MP-0 rankings of the best CO energy were uncorrelated (Spearman 0.03), and MACE-MP-0 gave -0.06 eV for CO on Ni(111), far too weak (see `docs/results/adsorption_summary.csv`). Before trusting a calculator on a family of surfaces, check one surface against a DFT value or an established trend, and do not use the ranking if it fails.
- No solvent, potential or coverage effects, and no transition states. Adsorption energy is not activity.

## Output format
```
Surface, facet, slab size, calculator, adsorbate and reference
Table: start site, final site, E_ads (eV), height, neighbours, converged
Best site; agreement across calculators if more than one was run; limits that apply
```
