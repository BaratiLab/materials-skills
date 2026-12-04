---
name: ionic-liquid-co2
description: Prepare and evaluate CO2-solubility models for ionic liquids. Parses IL SMILES into cation and anion with a charge-balance check, converts mole fraction and molality, splits by ionic liquid, cation or anion with leakage counts, runs fingerprint baselines with T and P, and ranks functional groups by their association with uptake. Use for CO2 capture solvent screening or before trusting a GNN on IL data. RDKit; numpy.
---

# CO2 absorption in ionic liquids

Jian, Wang and Barati Farimani (arXiv 2210.01120) predicted CO2 absorption in ionic liquids with fingerprint models and graph neural networks (reported MAE 0.0137, R2 0.9884) and
explained predictions by the contribution of chemical fragments, which matched known chemistry of CO2 capture. IL datasets have a structure that makes evaluation easy to get wrong: each
IL is measured at many temperatures and pressures, and a few cations and anions recur across many ILs. This skill handles the chemistry bookkeeping and the splits, and sets the baseline.

## Workflow
1. **Parse every IL.** `python scripts/ilco2.py parse "CCCCn1cc[n+](C)c1.F[B-](F)(F)F"` assigns cation and anion by formal charge, checks the net charge is zero (2:1 salts included) and gives the molar mass. Fix or drop non-neutral entries.
2. **Unify units.** Solubility appears as mole fraction, molality or mass fraction. `units --x 0.35 --il "<SMILES>"` converts mole fraction to mol CO2 per kg IL and back (`--molality`). Keep one unit per table.
3. **Split by what you claim.** `split data.csv --by il --k 5 --out folds.csv` keeps all (T, P) points of one IL in one fold, and reports how many test rows still share a cation or anion with training. To claim
   transfer to new ions, use `--by cation` or `--by anion`. Random row splits put the same IL at a neighbouring pressure in training.
4. **Baseline.** `baseline data.csv --target x_co2 --t T --p P --by il` runs mean, ridge and k-NN on cation and anion Morgan counts plus T and P with the same grouping. A GNN must beat this on the same folds.
5. **Explain.** `fragments data.csv --target x_co2` lists functional groups (imidazolium, ammonium, phosphonium, carboxylate and acetate, CF3 and Tf2N, BF4, PF6, amine, ether, hydroxyl, long alkyl) with the mean target with and without each.
   Treat differences as hypotheses and check them at matched T and P; chemisorbing groups (amines, carboxylates) behave differently from physisorbing fluorinated anions.

## Checks and limits
- Solubility depends strongly on T and P; models must take both, and extrapolation in pressure beyond the training range is unreliable.
- Physical and chemical absorption follow different isotherms; flag task-specific ILs (amine, acetate) when mixing them with conventional ILs.
- Literature IL data contain duplicates and inconsistent units; deduplicate by canonical SMILES, T and P before splitting.
- Fragment statistics are confounded by co-occurrence (fluorinated anions with long chains); they explain the data, not the mechanism.

## Output format
```
Data: rows, ILs, cations, anions, T and P ranges, unit
Split: grouping, fold sizes, rows sharing ions with training
Baselines (MAE, R2) and the learned model on the same folds; top fragments with the caveat
```
