---
name: polymer-design
description: Validate and describe polymer repeat units written with two '*' attachment points (as in PolyInfo, PI1M, TransPolymer and Polymer-Agent), compute per-unit descriptors (mass, logP, TPSA, ring and aromatic fraction, rotatable-bond fraction, backbone and side-group size, hydrogen-bonding) and build capped head-to-tail oligomers for simulation. Use before predicting glass transition, density or conductivity of a polymer, when a language model proposes a polymer SMILES, or to prepare an oligomer for MD. Needs RDKit.
---

# Polymer repeat units

The lab's polymer work (TransPolymer for property prediction, Polymer-Agent for agent-driven polymer design, conducting-polymer biosensors) represents a polymer by its repeat unit with two
connection points. Language models get those strings subtly wrong: three stars, a disconnected fragment, a unit that is really a ring. This skill catches that and supplies the
descriptors and the oligomer a simulation needs.

## Workflow
1. **Validate every proposed unit.** `python scripts/polymer.py check "*CC(*)c1ccccc1"` requires exactly two `*`, each bonded to one atom, one connected fragment. It returns the canonical SMILES,
   the repeat-unit mass (checked against the monomer formula in the tests for ten reference polymers), the H-capped formula, the backbone atoms between attachments and whether both
   attachments sit on the same atom.
2. **Describe it.** `python scripts/polymer.py descriptors "<unit>"` gives logP, TPSA, donors and acceptors, ring and aromatic fraction, sp3 fraction, rotatable bonds per heavy atom,
   heteroatom fraction and the backbone/side-group split. Rigid, aromatic units tend to have higher glass transition temperatures; flexible sp3 backbones lower; this is qualitative.
3. **Build an oligomer** for MD or for a molecule-level model: `python scripts/polymer.py oligomer "*CC*" --n 8` returns the hydrogen-capped head-to-tail chain, its formula and mass.
   Check the mass equals n x unit mass + 2.016.
4. **Tabulate** a set with `python scripts/polymer.py table units.csv --col smiles --out units_desc.csv` (invalid rows are kept and flagged `valid=0`), then train or evaluate a property model with
   `crystal-property-ml`-style baselines on your own data and splits; keep the learned model from the source paper separate and compare it with a mean and k-NN baseline.
5. **Record** the descriptors with `materials-pipeline record`.

## Checks and limits
- Head-to-tail only. Tacticity, regiochemistry, branching, crosslinking, end groups and chain length distribution are not represented.
- Copolymers are lists of units and fractions, not a single SMILES; compute descriptors per unit and weight them yourself.
- The descriptors are molecular, computed on the capped unit. Polymer properties (Tg, crystallinity, mechanical strength) also depend on processing and molecular weight.
- Condensation polymers: write the unit with the linking atoms inside the unit (PET, nylon), as in `polymer.py list`, so the attachments are atoms of the backbone.

## Output format
```
Repeat unit (canonical), valid yes/no with the reason
Mass, formula, backbone length, descriptors; oligomer SMILES and mass if built
What to compute or measure next
```
