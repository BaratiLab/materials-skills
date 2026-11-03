---
name: alloy-design
description: Compute alloy descriptors from a composition (valence electron concentration, atomic-size mismatch, electronegativity spread, mixing entropy, mean melting point and density) and apply the standard phase-formation rules for multi-principal-element and high-entropy alloys (size mismatch under 6.6%, Omega >= 1.1, Guo's VEC rule for fcc versus bcc). Enumerates equimolar candidates from an element palette and screens a CSV of compositions. Use for alloy generation and triage before property prediction (AlloyBERT, crystal-property-ml), steels and superalloys, and refractory or Cantor-type alloys. Standard library only; mixing enthalpy and Omega need pair enthalpies you supply.
---

# Alloy design: descriptors and phase rules

The alloy arm of the lab's materials work (AlloyBERT for alloy property prediction, agentic alloy evaluation for additive manufacturing, RL for ternary-alloy surface kinetics) starts from
a composition. This skill turns a composition into the physical descriptors that decades of high-entropy-alloy work use to decide whether a single solid solution is plausible, and
generates candidates from a palette. It is the "generate and triage" stage for metals.

## Workflow
1. **One alloy.** `python scripts/alloy.py descriptors Al0.5CoCrFeNi` gives atomic fractions, VEC, delta (size mismatch, %), dX, mixing entropy (R and J/mol/K), mean melting point,
   rule-of-mixtures density, and a rules block: `size_mismatch_ok`, `vec_phase_hint` (fcc / bcc / fcc+bcc mixture), `entropy_class`.
2. **Add interaction data when the answer depends on it.** Mixing enthalpy and Omega need pair enthalpies; the skill does not invent them. Supply equiatomic binary values (kJ/mol) from a source you can cite:
   ```bash
   python scripts/alloy.py descriptors CoCrFeNi --pairs pairs.json      # adds dH_mix_kJ_mol, omega, omega_ok
   ```
3. **Generate.** `python scripts/alloy.py enumerate Co Cr Fe Mn Ni Al Ti --size 4 5 --require Fe --rule fcc --top 20 --csv-out cand.csv` lists equimolar alloys from the palette,
   smallest mismatch first. `--rule fcc|bcc|ss` keeps those the VEC rule or the mismatch/Omega rules favour.
4. **Screen a table.** `python scripts/alloy.py screen table.csv --col composition --out screened.csv` appends every descriptor and rule to each row. Feed the result to
   `crystal-property-ml` (strength, hardness) and `materials-pipeline record`.
5. **Check the rule against the answer you know.** Cantor CoCrFeMnNi (VEC 8.0, fcc) and AlCoCrFeNi (VEC 7.2, mixed fcc/bcc) are the sanity checks; the tests assert them.

## Checks and limits
- The rules are necessary-condition filters from empirical phase maps; they misclassify alloys with strong ordering (B2, sigma, Laves) and anything processed away from equilibrium.
  Treat `solid_solution_candidate` as "worth a calculation", not "single phase".
- Radii are metallic radii (Fe 1.26 A) from pymatgen, so delta can differ from a paper that used another table by a few tenths of a percent.
- VEC is for transition-metal and sp-metal alloys. Interstitials (C, N, B) are not handled by these rules; steels need composition-property models, not phase rules.
- Equimolar enumeration says nothing about whether the alloy can be made, its oxidation, or its cost. Cu and Zn segregate or evaporate; Al/Ti drive intermetallics.
- Density by rule of mixtures ignores volume change on mixing (usually under 1%).

## Output format
```
Composition (atomic fractions); descriptors table
Rule results (mismatch, VEC phase hint, Omega if pair data given) and which are necessary vs sufficient
Candidate list with the rule that selected it; what to compute or measure next
```

## References
- `references/elements.json`: element data (shared with the other materials skills).
