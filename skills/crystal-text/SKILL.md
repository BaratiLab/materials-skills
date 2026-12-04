---
name: crystal-text
description: Write structured text descriptions of crystals from CIFs for language-model property prediction (Text to Band Gap, MatInformer-style encoders): composition, crystal system and space group, lattice, density, nearest-neighbour distance and coordination, optional extra properties. Scans texts for the target's name or value (label leakage) and estimates token lengths. Use before fine-tuning RoBERTa, T5, Llama or MatSciBERT on materials text. ase, numpy; spglib.
---

# Crystal text descriptions (Text to Band Gap)

Text to Band Gap (Yeh, Ock, Chandrasekhar, Maheshwari, Barati Farimani, arXiv 2501.03456) fine-tuned RoBERTa, T5, Llama-3 and MatSciBERT with a regression head to predict semiconductor band gaps
from text describing composition, crystal system, space group and other structural and electronic properties, written either as a fixed template or as ChatGPT-generated narrative.
MatInformer (in `crystal-property-ml`) and CatBERTa (in `adsorption-energy-ml`) take the same text-first route. Text inputs make it easy to slip the answer into the input. This skill writes
reproducible template descriptions and checks them for leakage and length.

## Workflow
1. **Describe.** `python scripts/crystext.py describe GaAs.cif` gives one string: formula, elements, crystal system, space group (spglib), lattice parameters, sites, volume per atom, density,
   nearest-neighbour distance and mean coordination. Add known, non-target properties with `--extra formation_energy=-0.37`.
2. **Tabulate.** `table cifs/ --out texts.csv --props props.csv --id id` describes a folder, appending property columns from `props.csv` as text. Include only properties available at prediction time.
3. **Scan for leakage.** `leak texts.csv --target band_gap --values targets.csv --id id` flags texts that mention the target (band gap, bandgap, gap) or contain its value. Remove such fields; also remove
   properties computed in the same calculation as the target (DFT gaps, "metallic" flags). Value matches can be coincidental (a lattice number near the gap); inspect each flagged row.
4. **Check length.** `lengths texts.csv --max-tokens 512` estimates word-piece counts; run the real tokenizer before training.
5. **Split and baseline.** Split by chemical system (`crystal-property-ml split`) and compare the language model with composition baselines on the same split (`crystal-property-ml cv`) and `materials-eval`.

## Checks and limits
- Template and narrative texts carry the same information; gains from narratives must be tested on the same split, not assumed.
- Missing spglib gives "unknown" crystal systems rather than guesses; install it for real use.
- Polymorphs share formulas; without space group and lattice text they collapse to one input.
- Text models inherit the DFT band-gap underestimate of their labels; say which functional produced the targets.

## Output format
```
Template fields used; extra properties and why they are allowed
Leakage scan result (rows flagged and fixed); token length range
Language model vs baselines on a chemical-system split
```
