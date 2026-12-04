# Tutorial: Materials Knowledge Navigation Agent (structures an agent can trust)

**Skill:** [`crystal-structure-tools`](https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-structure-tools) · **Paper:**
- Genmao Zhuang, Amir Barati Farimani, *From Natural Language to Materials Discovery: The Materials Knowledge Navigation Agent*, arXiv 2026, [arXiv:2602.11123](https://arxiv.org/abs/2602.11123)

The Materials Knowledge Navigation Agent lets a language model navigate materials knowledge from plain-language questions. Before an agent can reason about a structure it needs a parser that does not guess: this skill reads CIFs with their symmetry operations, checks distances, charge balance and density, and builds prototypes. The agent's model-side navigation stays in the paper's repository; this is the deterministic layer under it.

## Use cases
- **Gatekeeping generated structures:** reject a CIF with overlapping atoms or an impossible charge balance before it reaches a relaxation.
- **Building starting points:** rocksalt, fcc, bcc and other prototypes with a chosen lattice constant.
- **Reading someone else's CIF:** symmetry-expanded sites, cell, density and space group.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/crystal-structure-tools ~/.claude/skills/   # or: npx skills add ./ --skill crystal-structure-tools
pip install numpy      # optional: spglib for space groups
cd skills/crystal-structure-tools && mkdir -p work
```

## 1. Formula, mass and charge balance
A formula with parentheses is expanded, and common oxidation states are checked.

```bash
python scripts/crystal.py formula 'Ca(OH)2' --charge
```
```
{
 "formula": "CaH2O2",
 "atoms_per_formula_unit": 5.0,
 "molar_mass_g_mol": 74.0927,
 "charge_balance": {
  "status": "common",
  "assignments": [
   {
    "Ca": 2,
    "H": 1,
    "O": -2
   }
  ]
 }
}
```

## 2. Build a prototype
Eight sites make the rocksalt conventional cell.

```bash
python scripts/crystal.py proto rocksalt Na Cl --a 5.64 --out work/nacl.cif
```
```
{"written": "work/nacl.cif", "prototype": "rocksalt", "sites": 8}
```

```bash
python scripts/crystal.py parse work/nacl.cif
```
```
{
 "name": "rocksalt_NaCl",
 "formula": "NaCl",
 "n_sites": 8,
 "cell": {
  "a": 5.64,
  "b": 5.64,
  "c": 5.64,
  "alpha": 90.0,
  "beta": 90.0,
  "gamma": 90.0
 },
 "volume_A3": 179.4061
}
```

## 3. Validate it
`validate` exits with code 1 when a hard check fails (overlapping atoms, a nonsensical cell), so an agent can branch on the exit code.

```bash
python scripts/crystal.py validate work/nacl.cif
```
```
{
 "density_g_cm3": 2.164,
 "min_distance_A": 2.82,
 "charge": {
  "status": "balanced",
  "example": {
   "Cl": -1,
   "Na": 1
  }
 },
 "close_contacts": [],
 "problems": [],
 "valid": true
}
```

## 4. Space group
When spglib is installed the skill reports the space group and number of operations.

```bash
python scripts/crystal.py symmetry work/nacl.cif
```
```
{"space_group": "Fm-3m", "number": 225, "n_operations": 192, "symprec": 0.01}
```

## What this does not show
- Validation is geometric and chemical bookkeeping; it does not say whether a structure is stable.
- The agent's knowledge navigation from the paper is not reproduced here.

Run the skill's tests with `python skills/crystal-structure-tools/tests/*.py`. [← Back to the skills](../index.md)
