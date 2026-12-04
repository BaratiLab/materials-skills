---
name: xc-functional-check
description: Check a proposed DFT exchange-correlation functional before and after fitting. Tests an exchange enhancement factor against exact constraints (uniform-gas limit, gradient coefficient, local Lieb-Oxford bound, positivity, monotonicity), scores benchmark energies per dataset with WTMAD-2-style weighting and normalized error ratios against a baseline such as wB97M-V, and checks train/validation/test splits. Use for agent- or symbolic-regression-discovered functionals. Standard library.
---

# Exchange-correlation functional checks

Agent-guided discovery of XC functionals (Chandrasekhar, Barati Farimani, arXiv 2611.13329; code at BaratiLab/DFT_functional_agentic_searcher) connected LLM agents to a GPU evaluator with
training-only fitting, persistent memory, and self-consistent and external evaluation. The resulting 13-parameter functional O159 lowered the held-out MGCDB84 test error of wB97M-V by
11.7 % self-consistently and reached a mean normalized error ratio of 1.139 on 36 GSCDB137 datasets (wB97M-V 1.144, GAS22 1.190). The paper's point is that gains must survive
self-consistency, external data and physical scrutiny. This skill is the cheap part of that scrutiny: constraint checks on the functional form and honest bookkeeping of errors and splits.

## Workflow
1. **Check the form before fitting.** `python scripts/xc.py constraints --expr "1 + k - k/(1 + mu*s**2/k)" --param k=0.804 --param mu=0.21951` evaluates Fx(s) on 0 <= s <= 10 and reports
   Fx(0) (must be 1), the small-s coefficient (GE2 10/81, PBE 0.2195), the local Lieb-Oxford bound Fx <= 1.804, positivity and monotonicity. Built-ins: `--form lda|pbe|pbesol|revpbe|rpbe`.
   Expressions accept arithmetic, `s`, named parameters and exp/log/sqrt/tanh/atan/asinh only.
2. **Fix the splits.** Put reactions in a CSV (`dataset, reaction, reference, <functional columns>, split`) and run `splits energies.csv --split split`: no reaction may sit in two splits. Fit on train only, select on validation, touch test once.
3. **Score.** `errors energies.csv --baseline wB97M-V --split split --only test` gives per-dataset MAE and RMSD (kcal/mol), a WTMAD-2-style total (56.84 / mean|reference| weights) and, against the baseline, per-dataset error ratios, their mean, and how many datasets improve.
4. **Report non-SCF and SCF separately.** Fixed-density screening is a filter; only self-consistent energies on held-out and external sets support a claim.
5. Check that new terms have physical content (e.g. which density regions a density window acts on) and compare against a refitted control without the new term, as the paper did.

## Checks and limits
- The local Lieb-Oxford bound is sufficient, not necessary; violating it is a warning (revPBE does), not proof of failure.
- These constraint checks cover GGA exchange forms in s; correlation, meta-GGA (iso-orbital indicator) and range-separated terms need their own constraints.
- A lower mean error that comes from a few datasets is fragile; read the per-dataset ratios and the count of datasets improved.
- WTMAD-2 weighting amplifies small-energy datasets (noncovalent interactions); report the unweighted MAE too.
- Benchmark references carry their own errors (CCSD(T) extrapolations); differences below ~0.1 kcal/mol are not meaningful.

## Output format
```
Functional form and parameters; constraint table (pass/fail with values)
Splits and counts; per-dataset MAE and ratio to baseline; WTMAD-2-style total; mean normalized ratio
Non-SCF vs SCF; external evaluation; verdict and limits
```
