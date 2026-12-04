# Tutorial: Adsorb-Agent and Catalyst-Agent (adsorption sites and energies)

**Skill:** [`catalyst-adsorption`](https://github.com/BaratiLab/materials-skills/tree/main/skills/catalyst-adsorption) · **Papers:**
- Janghoon Ock, Radheesh Sharma Meda, Tirtha Vinchurkar, Yayati Jadhav, Amir Barati Farimani, *Adsorb-Agent: Autonomous Identification of Stable Adsorption Configurations via Large Language Model Agent*, arXiv 2024, [arXiv:2410.16658](https://arxiv.org/abs/2410.16658)
- Achuth Chandrasekhar, Janghoon Ock, Amir Barati Farimani, *Catalyst-Agent: Autonomous heterogeneous catalyst screening with an LLM Agent*, arXiv 2026, [arXiv:2603.01311](https://arxiv.org/abs/2603.01311)

Adsorb-Agent searches for stable adsorption configurations and Catalyst-Agent screens heterogeneous catalysts. The skill implements the mechanical part: build a slab, enumerate top, bridge and hollow sites, place the adsorbate, relax each start and rank the distinct minima, with the calculator named in every result.

## Use cases
- **A site scan** for a molecule on a chosen facet.
- **Ranking minima:** distinct final sites with energy, height and neighbours.
- **Describing the winner** as a sentence for a language model or a dataset.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/catalyst-adsorption ~/.claude/skills/   # or: npx skills add ./ --skill catalyst-adsorption
pip install numpy ase          # optional: mace-torch
cd skills/catalyst-adsorption && mkdir -p work
```

## 1. Build a Pt(111) slab
Four layers, 3×3, 10 Å of vacuum on each side.

```bash
python scripts/adsorb.py slab Pt --facet fcc111 --size 3 3 4 --vacuum 10 --out work/pt111.cif
```
```
{"written": "work/pt111.cif", "atoms": 36, "layers": 4, "cell": [8.3156, 8.3156, 26.7896, 90.0, 90.0, 60.0]}
```

## 2. Enumerate the sites
The primitive cell has top, bridge and two hollow sites.

```bash
python scripts/adsorb.py sites work/pt111.cif
```
```
{
 "nearest_neighbour_A": 2.772,
 "n_sites": 6,
 "by_kind": {
  "bridge": 3,
  "fcc": 1,
  "hcp": 1,
  "top": 1
 }
}
```

## 3. Relax CO from every site
With EMT, CO on Pt(111) ends in a three-fold hollow at −0.54 eV, with the bridge close behind. The first minimum reported is shown.

```bash
python scripts/adsorb.py energy work/pt111.cif CO --calc emt --out work/CO
```
```
{
 "calculator": "emt",
 "adsorbate": "CO",
 "reference": "1 x CO(g)",
 "n_sites_tried": 6
}
```

## What this does not show
- EMT places CO in hollow sites on fcc(111) metals. For Pt(111), experiment is generally reported to favour the atop site while semi-local DFT favours hollow sites, so a hollow minimum is not evidence of the real site; the two calculators in this repo rank eight metals in uncorrelated orders (Spearman 0.03), and no DFT reference was run. Treat the energies as a demonstration of the workflow.
- Adsorption energies are referenced to the gas-phase molecule computed with the same calculator.

Run the skill's tests with `python skills/catalyst-adsorption/tests/*.py`. [← Back to the skills](../index.md)
