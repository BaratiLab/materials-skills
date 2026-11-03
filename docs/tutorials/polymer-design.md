# Tutorial: Polymer-Agent (repeat units an agent can trust)

**Skill:** [`polymer-design`](https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-design) · **Paper:**
- Vani Nigam, Achuth Chandrasekhar, Amir Barati Farimani, *Polymer-Agent: Large Language Model Agent for Polymer Design*, arXiv 2026, [arXiv:2601.16376](https://arxiv.org/abs/2601.16376)

Polymer-Agent uses a language model to propose and refine polymers. The proposals arrive as SMILES with two `*` attachment points, and a surprising share are malformed. This skill validates a repeat unit, describes it, builds a hydrogen-capped oligomer for simulation, and tabulates a set with invalid rows flagged, not dropped.

## Use cases
- **Validating proposals:** exactly two attachment points, one connected fragment.
- **Describing a unit:** logP, polar surface, ring and sp3 fractions, backbone and side-group sizes.
- **Preparing for simulation:** an n-mer with capped ends and its mass.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/polymer-design ~/.claude/skills/   # or: npx skills add ./ --skill polymer-design
pip install rdkit
cd skills/polymer-design
```

## 1. Validate a repeat unit
Polystyrene's unit.

```bash
python scripts/polymer.py check '*CC(*)c1ccccc1'
```
```
{
 "smiles": "*CC(*)c1ccccc1",
 "repeat_unit_mass_g_mol": 104.152,
 "capped_formula": "C8H10",
 "heavy_atoms_per_unit": 6,
 "backbone_atoms_between_attachments": 2,
 "attachment_atoms": [
  1,
  2
 ],
 "same_attachment_atom": false,
 "stereocentres": 1,
 "valid": true
}
```

## 2. Describe it
The flexibility note is qualitative, as it says.

```bash
python scripts/polymer.py descriptors '*CC(*)c1ccccc1'
```
```
{
 "mass_per_unit": 104.152,
 "logP": 2.249,
 "TPSA": 0.0,
 "rings": 1,
 "aromatic_fraction": 0.75,
 "fraction_sp3": 0.25,
 "backbone_atoms": 2,
 "side_group_atoms": 6,
 "flexibility_note": "high rotatable fraction and sp3 backbone suggest a low Tg; rings and aromatic fraction raise it (qualitative)"
}
```

## 3. Build a tetramer
Head-to-tail, hydrogen-capped.

```bash
python scripts/polymer.py oligomer '*CC(*)c1ccccc1' --n 4
```
```
{
 "n": 4,
 "smiles": "CC(CC(CC(CCc1ccccc1)c1ccccc1)c1ccccc1)c1ccccc1",
 "formula": "C32H34",
 "mass_g_mol": 418.624,
 "chain_length_check": "ends are capped with hydrogen; unit connectivity is head-to-tail"
}
```

## 4. A malformed proposal
The command exits with code 1, and the message names the problem.

```bash
python scripts/polymer.py check '*CC'
```
```
(exit code 1: error: a repeat unit needs exactly two '*' attachment points, found 1)
```

## What this does not show
- Descriptors are RDKit calculations on the repeat unit, not measured polymer properties.
- The learned property models of the paper are not included.

Run the skill's tests with `python skills/polymer-design/tests/*.py`. [← Back to the skills](../index.md)
