---
name: adsorption-energy-ml
description: Prepare and evaluate machine-learned adsorption-energy models. Writes CatBERTa-style text (adsorbate </s> bulk and facet </s> atom neighbours) from tables or structures, makes OC20-style out-of-distribution splits with a leakage report, builds named site/bulk/adsorbate features, runs grouped baselines (mean, ridge, k-NN) with EwT, permutation importance and the energy-difference check. Use before training or trusting CatBERTa, multimodal or GNN adsorption models. numpy; ase for structures.
---

# Learning adsorption energies

The lab's catalysis models predict adsorption energy without a relaxation: CatBERTa (Ock, Guntuboina, Barati Farimani, arXiv 2309.00563) reads a text description of the
adsorbate-catalyst system with a RoBERTa encoder; the multimodal model (Ock, Badrinarayanan, Magar, Antony, Barati Farimani, arXiv 2401.07408) aligns that text with a graph
embedding; the explainable study (Vinchurkar, Ock, Barati Farimani, arXiv 2405.20397) asks which physically named features carry the prediction. The trained models stay in their
repositories (hoon-ock/CatBERTa, hoon-ock/multi-view). This skill is what has to be right around them: the input text, splits that do not leak, the baseline to beat, the importance
analysis and the energy-difference check that CatBERTa reported.

## Workflow
1. **Write the inputs.** From a table: `python scripts/adsml.py text-table systems.csv --out texts.csv` (columns `adsorbate, bulk, miller`, optional `connections` like `C:Pt,Ni;O:`).
   From a structure (adsorbate atoms last, as in OC20 and `catalyst-adsorption`): `python scripts/adsml.py text adslab.cif --adsorbate-atoms 2 --bulk Pt3Ni --miller 1 1 1`
   gives `*CO</s>Pt3Ni (1 1 1)</s>C [Ni Pt] O []`, neighbours within 1.25 x the sum of covalent radii. Use initial structures for an initial-structure-to-relaxed-energy model and say which.
   This is a simplified first-shell variant. The released CatBERTa data (`str4` in hoon-ock/CatBERTa) is richer: no `*`, the slab formula with counts, and per binding atom its site type and
   second-shell neighbours (`COCH2OH</s>S8Mo6 (1 1 0)</s>[C Mo Mo bridge [...] [...]]`). Use this text to train your own model; to run their checkpoints, generate text with their code.
2. **Split before anything else.** `python scripts/adsml.py split systems.csv --by both --test-frac 0.2 --out split.csv` holds out adsorbates and bulks and labels rows `train`, `id`,
   `ood_ads`, `ood_cat`, `ood_both`. The leakage count must be 0. Report each test split separately; in-distribution numbers alone overstate transfer.
3. **Featurize and set the bar.** `featurize` writes named features: binding-site element statistics (electronegativity, radius, group, row, valence electrons, coordination), bulk
   composition means, Miller index, adsorbate atom counts and binding-atom electronegativity. `cv systems.csv --target energy --group bulk` gives grouped k-fold MAE, RMSE, EwT (|error| < 0.02 eV) and within-0.1 eV
   for mean, ridge and k-NN. A learned model that does not beat grouped ridge has not shown it learned surface chemistry.
4. **Explain.** `importance systems.csv --target energy --group bulk` reports the held-out MAE increase when each feature is shuffled. Read groups (site, bulk, adsorbate), not single
   correlated columns. Agreement with chemistry (binding-site electronegativity and d-filling, adsorbate binding atom) is a sanity check; a facet index at the top is a warning about the data.
5. **Check differences, not only energies.** `delta preds.csv --true energy --pred pred --key system` compares the error on energy differences within a system (same adsorbate and bulk,
   different sites or facets) with the error on energies. Independent errors give about sqrt(2) x the MAE; less means errors cancel, which is what ranking configurations needs.
6. **Hand off.** Text goes to the CatBERTa or multimodal code; the best configuration still needs `catalyst-adsorption` or DFT; record metrics with `materials-pipeline record`.

## Checks and limits
- Never compare energies across reference schemes: OC20 references adsorbates to H2O, H2, CO and N2 gas; other datasets use different references. Keep one scheme per table.
- Random splits leak: the same bulk with another adsorbate is nearly a duplicate. Group by bulk (and adsorbate) for every claim about new catalysts.
- EwT at 0.02 eV is strict; most ML models score a few percent on OC20. Report it next to MAE, not instead of it.
- The text drops geometry beyond neighbour lists, so two configurations with the same neighbours get the same string; count such collisions before training.
- Feature importance explains a model, not the physics; correlated features (row and radius) split credit.

## Output format
```
Data: rows, adsorbates, bulks, reference scheme, split sizes and leakage count
Baselines per split: MAE, RMSE, EwT_0.02, within_0.1 (mean, ridge, k-NN, then the learned model)
Top features by group; energy-difference MAE vs energy MAE and ordering accuracy
What the result does and does not support
```

<!-- where-this-fits:start (generated by tools/make_fit_sections.py) -->
## Where this fits

- `catalyst` flow, **adsorb** stage (fills `e_ads_eV`): comes after `mlip-relaxation`, `phase-stability`, `simulation-input-lint` (relax); hands on to `catalyst-screening` (screen).
- Trust ladder, rung 6 of 6 (**models**): Is the split grouped the way the model will be used, is there a baseline, and does the gain survive a paired test? Checked alongside `materials-eval`, `crystal-property-ml`, `crystal-text`, `polymer-property-ml`, `ionic-liquid-co2`.

The `materials-pipeline` skill lists the flows (`pipeline.py stages`) and this ladder (`pipeline.py checks`).
<!-- where-this-fits:end -->
