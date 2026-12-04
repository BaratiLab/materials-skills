# Tutorial: DistMLIP (relaxation with a named calculator)

**Skill:** [`mlip-relaxation`](https://github.com/BaratiLab/materials-skills/tree/main/skills/mlip-relaxation) · **Paper:**
- Kevin Han, Bowen Deng, Amir Barati Farimani, Gerbrand Ceder, *DistMLIP: A Distributed Inference Platform for Machine Learning Interatomic Potentials*, arXiv 2025, [arXiv:2506.02023](https://arxiv.org/abs/2506.02023)

DistMLIP distributes inference of machine-learning interatomic potentials. The skill is the everyday layer on top of such potentials: relax a structure or fit an equation of state with ASE, using either the effective-medium potential (EMT) or the MACE-MP-0 foundation model, and always say which calculator produced the number.

## Use cases
- **Relaxing a generated structure** before a property model sees it.
- **Equation of state:** equilibrium volume, bulk modulus and its pressure derivative.
- **Comparing calculators** on the same structure.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/mlip-relaxation ~/.claude/skills/   # or: npx skills add ./ --skill mlip-relaxation
pip install numpy ase          # optional: mace-torch for MACE-MP-0 (weights download on first use)
cd skills/mlip-relaxation && mkdir -p work
```

## 1. What is installed?
The skill states what each calculator covers and where it is weak.

```bash
python scripts/relax.py calcs
```
```
{
 "emt": {
  "available": true,
  "covers": [
   "Ag",
   "Al",
   "Au",
   "C",
   "Cu",
   "H",
   "N",
   "Ni",
   "O",
   "Pd",
   "Pt"
  ],
  "note": "effective-medium theory; fast; qualitative for metals, not for oxides or semiconductors"
 },
 "mace-mp": {
  "available": true,
  "covers": "89 elements (Materials Project trajectories, PBE/PBE+U)",
  "note": "universal ML potential; softens bonds, so expect underestimated forces and stiffness; first use downloads weights"
 }
}
```

## 2. Start from a deliberately wrong cell
fcc Cu at 3.8 Å (experiment: 3.615 Å).

```bash
python ../crystal-structure-tools/scripts/crystal.py proto fcc Cu --a 3.8 --out work/cu.cif
```
```
{"written": "work/cu.cif", "prototype": "fcc", "sites": 4}
```

## 3. Relax it
The cell relaxes in three steps to 3.589 Å with EMT, 0.7% below experiment, the number the EMT benchmark in the README reports for Cu. The calculator is named in the output.

```bash
python scripts/relax.py relax work/cu.cif --calc emt --out work/cu_relaxed.cif
```
```
{
 "calculator": "emt",
 "converged": true,
 "steps": 3,
 "volume_change_pct": -15.783,
 "energy_change_eV_per_atom": -0.125106,
 "lattice_A": [
  3.58853,
  3.58853,
  3.58853,
  90.0,
  90.0,
  90.0
 ]
}
```

## 4. Equation of state
A nine-point fit around the minimum.

```bash
python scripts/relax.py eos work/cu_relaxed.cif --calc emt
```
```
{
 "calculator": "emt",
 "V0_per_atom_A3": 11.5706,
 "B0_GPa": 133.06,
 "B0_prime": 3.914
}
```

## What this does not show
- Across 21 cubic crystals started 5% too large, MACE-MP-0 lattice constants are on average 0.98% too large and EMT on seven fcc metals has a mean absolute error of 0.67% (`docs/results/relax_summary.csv`).
- EMT is qualitative for metals only; MACE-MP-0 softens bonds. Neither is a DFT calculation.

Run the skill's tests with `python skills/mlip-relaxation/tests/*.py`. [← Back to the skills](../index.md)
