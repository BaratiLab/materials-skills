# Tutorial: Deep reinforcement learning for graphene nanopores (geometry and sieving)

**Skill:** [`membrane-nanopore`](https://github.com/BaratiLab/materials-skills/tree/main/skills/membrane-nanopore) · **Paper:**
- Yuyang Wang, Zhonglin Cao, Amir Barati Farimani, *Deep Reinforcement Learning Optimizes Graphene Nanopores for Efficient Desalination*, arXiv 2021, [arXiv:2101.07399](https://arxiv.org/abs/2101.07399)

The paper uses reinforcement learning to design graphene nanopores for desalination, with molecular dynamics as the reward. This skill covers the geometry and the size-exclusion screen around it: carve a pore, measure its effective diameter and opening area, and test which hydrated ions fit.

## Use cases
- **Candidate pores:** carve circular pores of chosen radius and get the effective diameter.
- **First-pass selectivity:** which hydrated and bare ions a pore can pass.
- **Flux bookkeeping:** water and ion crossings from an MD trajectory to flux and rejection.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/membrane-nanopore ~/.claude/skills/   # or: npx skills add ./ --skill membrane-nanopore
pip install numpy
cd skills/membrane-nanopore && mkdir -p work
```

## 1. Carve a pore
A 2.5 Å carve radius removes 7 atoms and leaves an effective diameter of 1.72 Å.

```bash
python scripts/membrane.py pore --size 2.5 --out pore.xyz
```
```
{"written": "work/pore.xyz", "atoms": 153, "removed": 7, "effective_diameter_A": 1.72, "opening_area_A2": 6.34, "cell_A": [19.676, 21.3]}
```

## 2. Which ions fit?
For a 5.2 Å pore, water passes and every hydrated ion is excluded by size, though each would fit if dehydrated.

```bash
python scripts/membrane.py sieve --diameter 5.2 --ions Na+ Cl- K+ Ca2+
```
```
{
 "pore_diameter_A": 5.2,
 "water_passes": true,
 "verdict": "water passes, all hydrated ions excluded by size"
}
```
Per-ion fields (`hydrated_diameter_A`, `bare_diameter_A`, `passes_hydrated`, `passes_if_dehydrated`) are in the full output.
## What this does not show
- Size exclusion is a screen: real pores dehydrate ions, and charge and chemistry matter.
- The reinforcement-learning agent and MD of the paper are not reproduced; `flux` reads your own MD output.

Run the skill's tests with `python skills/membrane-nanopore/tests/*.py`. [← Back to the skills](../index.md)
