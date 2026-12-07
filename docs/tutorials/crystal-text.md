# Tutorial: Text to Band Gap (crystal descriptions without leakage)

**Skill:** [`crystal-text`](https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-text) · **Source:**
- Ying-Ting Yeh, Janghoon Ock, Achuth Chandrasekhar, Shagun Maheshwari, Amir Barati Farimani, *Text to Band Gap: Pre-trained Language Models as Encoders for Semiconductor Band Gap Prediction*, arXiv 2025, [arXiv:2501.03456](https://arxiv.org/abs/2501.03456)

Template descriptions for three crystals, then a leakage scan against their (experimental) band gaps.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill crystal-text
pip install numpy ase spglib
cd skills/crystal-text
cp -r ../../docs/tutorials/data/crystal-text/. .    # the tutorial's input files
```
Inputs used below (`train_cifs`, `gaps.csv`) are in [`docs/tutorials/data/crystal-text/`](data/crystal-text/). The structures are idealised prototypes built with `ase`, and the band gaps are rounded textbook values (see the [data README](data/README.md)); neither comes from a dataset.

## 1. Describe
```bash
python scripts/crystext.py describe train_cifs/GaAs.cif
```
```
{
 "id": "GaAs",
 "text": "Formula: GaAs. Elements: As, Ga. Crystal system: cubic. Space group: F-43m (216). Lattice: a=3.997 b=3.997 c=3.997 A, alpha=60.0 beta=60.0 gamma=60.0 deg. Sites: 2. Volume per atom: 22.58 A3. Density: 5.318 g/cm3. Nearest-neighbour distance: 2.448 A. Mean coordination: 4.00.",
 "space_group_number": 216,
 "crystal_system": "cubic",
 "note": "structured template; the paper also used LLM-written narratives, which need the same leakage scan"
}
```

## 2. Tabulate and scan for leakage
```bash
python scripts/crystext.py table train_cifs/ --out texts.csv
```
```
{
 "rows": 3,
 "out": "texts.csv",
 "example": "Formula: GaAs. Elements: As, Ga. Crystal system: cubic. Space group: F-43m (216). Lattice: a=3.997 b=3.997 c=3.997 A, alpha=60.0 beta=60.0 gamma=60.0 deg. Sites: 2. Volume per atom: 22.58 A3. Density: 5.318 g/cm3. Nearest-neighbour distance: 2.448 A. Mean coordination: 4.00.",
 "space_group_unknown": 0
}
```
```bash
python scripts/crystext.py leak texts.csv --target band_gap --values gaps.csv --id id
```
```
{
 "rows": 3,
 "mention_target": 0,
 "contain_target_value": 0,
 "examples": [],
 "clean": true,
 "note": "also remove properties computed together with the target (e.g. DFT gaps from the same calculation, electronic structure flags such as 'metallic')"
}
```

If `contain_target_value` is non-zero, inspect the flagged rows: a lattice number can coincide with a gap, but a stated gap must be removed.
