# Tutorial: AlloyBERT (descriptors and phase rules for alloy palettes)

**Skill:** [`alloy-design`](https://github.com/BaratiLab/materials-skills/tree/main/skills/alloy-design) · **Paper:**
- Akshat Chaudhari, Chakradhar Guntuboina, Hongshuo Huang, Amir Barati Farimani, *AlloyBERT: Alloy Property Prediction with Large Language Models*, arXiv 2024, [arXiv:2403.19783](https://arxiv.org/abs/2403.19783)

AlloyBERT predicts alloy properties from a composition string. This skill supplies what surrounds such a model: the classical descriptors of multi-principal-element alloys (valence electron concentration, atomic-size mismatch, mixing entropy, melting point) and the Guo and Zhang-Yang phase rules, applied to one alloy, to an enumerated palette, or to a table.

## Use cases
- **Screening a palette:** list every equimolar 4- and 5-element alloy from your elements and keep the ones the rules favour.
- **Explaining a candidate:** VEC, delta and entropy with a stated rule for each flag.
- **Feeding a property model:** screen a table of compositions and append the descriptors as features.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/alloy-design ~/.claude/skills/   # or: npx skills add ./ --skill alloy-design
pip install numpy      # none needed for descriptors and enumeration
cd skills/alloy-design
```

## 1. One alloy: the Cantor alloy
Equimolar CoCrFeMnNi.

```bash
python scripts/alloy.py descriptors CoCrFeMnNi
```
```
{
 "alloy": "CoCrFeMnNi",
 "fractions": {
  "Co": 0.2,
  "Cr": 0.2,
  "Fe": 0.2,
  "Mn": 0.2,
  "Ni": 0.2
 },
 "elements": 5,
 "vec": 8.0,
 "delta_pct": 1.122,
 "dX": 0.1384,
 "dS_mix_R": 1.6094,
 "dS_mix_J_mol_K": 13.382,
 "Tm_mix_K": 1801.2,
 "density_g_cm3": 8.025,
 "mean_atomic_mass": 56.081,
 "rules": {
  "size_mismatch_ok": true,
  "vec_phase_hint": "fcc",
  "entropy_class": "high",
  "solid_solution_candidate": true
 }
}
```

## 2. A non-equimolar alloy
Al0.5CoCrFeNi gets an `fcc+bcc mixture` hint, which is what the VEC rule says for a VEC between the fcc and bcc limits.

```bash
python scripts/alloy.py descriptors Al0.5CoCrFeNi
```
```
{
 "fractions": {
  "Al": 0.1111,
  "Co": 0.2222,
  "Cr": 0.2222,
  "Fe": 0.2222,
  "Ni": 0.2222
 },
 "vec": 7.667,
 "delta_pct": 4.385,
 "dS_mix_R": 1.5811,
 "rules": {
  "size_mismatch_ok": true,
  "vec_phase_hint": "fcc+bcc mixture",
  "entropy_class": "high",
  "solid_solution_candidate": true
 }
}
```

## 3. Enumerate a palette
All equimolar 4- and 5-element alloys from seven elements that contain Fe and pass the fcc rule. Over 11 elements the same command screens 792 equimolar alloys: 84 pass the fcc rule, 451 the bcc rule and 610 the size-mismatch rule alone.

```bash
python scripts/alloy.py enumerate Co Cr Fe Mn Ni Al Ti --size 4 5 --require Fe --rule fcc --top 5
```
```
CoFeMnNi       VEC  8.50 (fcc            ) delta  0.89%  dS 1.39R  Tm 1706 K  rho 8.26
CoCrFeMnNi     VEC  8.00 (fcc            ) delta  1.12%  dS 1.61R  Tm 1801 K  rho 8.03
CoCrFeNi       VEC  8.25 (fcc            ) delta  1.18%  dS 1.39R  Tm 1872 K  rho 8.17
{"shown": 3}
```

## What this does not show
- The rules are necessary conditions for a solid solution, not a phase diagram.
- Descriptors use tabulated elemental properties; no thermodynamic database is consulted.

Run the skill's tests with `python skills/alloy-design/tests/*.py`. [← Back to the skills](../index.md)
