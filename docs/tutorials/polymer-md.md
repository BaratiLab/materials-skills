# Tutorial: PolyJarvis (amorphous polymer MD: cell, convergence, Tg, modulus)

**Skill:** [`polymer-md`](https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-md) · **Source:**
- Alexander Zhao, Achuth Chandrasekhar, Amir Barati Farimani, *PolyJarvis: An LLM-Orchestrated Agent for Automated All-Atom Molecular Dynamics of Amorphous Homopolymers*, arXiv 2026, [arXiv:2604.02537](https://arxiv.org/abs/2604.02537)

PolyJarvis plans a polymer MD campaign with an agent and executes it with deterministic stages: EMC builds the cell, LAMMPS equilibrates it behind a convergence gate and computes density, Tg and bulk modulus. This tutorial runs the same arithmetic on a **synthetic** atactic-polystyrene-like data set (densities generated with a known Tg of 380 K), so the answers can be checked.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill polymer-md
cd skills/polymer-md
cp -r ../../docs/tutorials/data/polymer-md/. .    # the tutorial's input files
```
Inputs used below (`thermo.csv`, `cooling.csv`) are in [`docs/tutorials/data/polymer-md/`](data/polymer-md/).

## 1. Size the cell
```bash
python scripts/polymd.py box --unit-mass 104.15 --units 40 --chains 10 --density 1.05 --build-density 0.3
```
```
{
 "total_mass_g_mol": 41660.0,
 "volume_A3": 65883.9,
 "edge_A": 40.389,
 "chains": 10,
 "units_per_chain": 40,
 "build_edge_A": 61.322,
 "build_density": 0.3,
 "note": "build loosely, then compress and anneal (e.g. a 21-step style compression/decompression) before production",
 "check": "edge must exceed twice the cutoff (2 x 12 A = 24 A is typical); chains should not span the box (end-to-end distance < edge)",
 "edge_ok_for_12A_cutoff": true
}
```

## 2. Gate equilibration
The whole series is still relaxing at the start; the gate looks at the last half.

```bash
python scripts/polymd.py converge thermo.csv --col density  # output trimmed to the keys shown
```
```
{
 "mean": 1.030059,
 "drift_rel": 7.4e-05,
 "block_se": 2.8e-05,
 "converged": true,
 "fails": []
}
```

## 3. Glass transition from a cooling scan
```bash
python scripts/polymd.py tg cooling.csv --t T --y density  # output trimmed to the keys shown
```
```
{
 "tg_K": 381.4,
 "tg_95ci_K": [
  378.6,
  383.0
 ],
 "expansion_glassy_per_K": 0.00018889,
 "expansion_rubbery_per_K": 0.00056748,
 "hinge_improves_fit": true
}
```

## 4. Grade
```bash
python scripts/polymd.py grade --polymer aPS --density 1.04 --tg 380  # output trimmed to the keys shown
```
```
{
 "comparisons": [
  {
   "property": "density",
   "md": 1.04,
   "ref": 1.05,
   "rel_error": -0.0095,
   "pass": true
  },
  {
   "property": "Tg_K",
   "md": 380.0,
   "ref": 373.0,
   "error_K": 7.0,
   "pass": true
  }
 ],
 "passed": 2,
 "graded": 2
}
```

The simulated Tg passes the 30 K tolerance against 373 K; remember that MD cooling rates push Tg up by 10-30 K.
