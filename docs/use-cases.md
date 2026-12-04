# Use cases: Barati Farimani Lab research skills

23 skills in this library package Barati Farimani Lab papers as agent workflows. Each has a step-by-step tutorial with real outputs.

| Skill | Paper | Best for | Tutorial |
|---|---|---|---|
| `materials-literature-rag` | AMGPT (arXiv:2406.00031) · Material Database Agent (arXiv:2605.04278) | Page-cited answers from your own PDF library, plus the lab's materials reading list (43 papers) | [tutorial](tutorials/materials-literature-rag.md) |
| `crystal-structure-tools` | Materials Knowledge Navigation Agent (arXiv:2602.11123) | Parse CIFs with symmetry, validate distances, charge and density, build prototypes, space group | [tutorial](tutorials/crystal-structure-tools.md) |
| `alloy-design` | AlloyBERT (arXiv:2403.19783) | VEC, size mismatch, mixing entropy, melting point; Guo and Zhang-Yang phase rules; palette enumeration | [tutorial](tutorials/alloy-design.md) |
| `mof-design` | MOFGPT (arXiv:2506.00198) · MOFormer (arXiv:2210.14188) | Density, void fraction, largest cavity and pore-limiting diameter from a CIF | [tutorial](tutorials/mof-design.md) |
| `polymer-design` | Polymer-Agent (arXiv:2601.16376) | Validate repeat units, descriptors, capped oligomers | [tutorial](tutorials/polymer-design.md) |
| `polymer-property-ml` | TransPolymer (arXiv:2209.01307) | Chemistry-aware tokens, 'SMILES$descriptor' sequences, atom-rotation augmentation, polymer-grouped splits, leakage audit, fingerprint baselines | [tutorial](tutorials/polymer-property-ml.md) |
| `membrane-nanopore` | RL for graphene nanopores (arXiv:2101.07399) | Carve graphene pores, effective diameter, hydrated-ion sieving, MD flux and rejection | [tutorial](tutorials/membrane-nanopore.md) |
| `mlip-relaxation` | DistMLIP (arXiv:2506.02023) | Relax and fit equations of state with EMT or MACE-MP-0, always naming the calculator | [tutorial](tutorials/mlip-relaxation.md) |
| `catalyst-adsorption` | Adsorb-Agent (arXiv:2410.16658) · Catalyst-Agent (arXiv:2603.01311) | Build slabs, enumerate top, bridge and hollow sites, relax and rank adsorption energies | [tutorial](tutorials/catalyst-adsorption.md) |
| `catalyst-screening` | Catalyst-Agent (arXiv:2603.01311) | ORR, NRR, CO2RR and HER descriptor windows per facet, ORR limiting potential, strain and dopant nudges with a trial log | [tutorial](tutorials/catalyst-screening.md) |
| `adsorption-energy-ml` | CatBERTa (arXiv:2309.00563) · Multimodal adsorption (arXiv:2401.07408) · Explainable adsorption (arXiv:2405.20397) | CatBERTa-style text, OC20-style OOD splits, named features, grouped baselines with EwT, importance, energy-difference check | [tutorial](tutorials/adsorption-energy-ml.md) |
| `crystal-property-ml` | MatInformer (arXiv:2308.16259) · Crystal Twins (arXiv:2205.01893) | Magpie-style features, chemical-system splits, leakage report, baselines (mean, k-NN, ridge, forest) | [tutorial](tutorials/crystal-property-ml.md) |
| `additive-manufacturing` | Agentic AM alloy evaluation (arXiv:2510.02567) · MeltpoolNet (arXiv:2201.11662) | Rosenthal melt pool, keyhole and lack-of-fusion flags, power-speed windows, G-code lint | [tutorial](tutorials/additive-manufacturing.md) |
| `polymer-md` | PolyJarvis (arXiv:2604.02537) | Cell size for a target density, convergence gate, Tg from a cooling scan, bulk modulus, grading against references | [tutorial](tutorials/polymer-md.md) |
| `mlff-md-stability` | Beyond Force Metrics (arXiv:2506.14850) · Denoise pretraining (arXiv:2303.02216) · Masked pretraining (arXiv:2402.15921) · GAMD (arXiv:2112.03383) | Force-field accuracy plus MD stability time, NVE drift, RDF error and force smoothness | [tutorial](tutorials/mlff-md-stability.md) |
| `thermal-transport-md` | MoS2 thermal transport (arXiv:1811.07336, 2007.05032, 1901.02447) | Green-Kubo and NEMD thermal conductivity, interface conductance, size extrapolation, unit conversion | [tutorial](tutorials/thermal-transport-md.md) |
| `water-model-validation` | Single-site water agents (BaratiLab/Single-Site-Water-AI-Agents) | Density, compressibility, expansion, finite-size-corrected diffusion and heat of vaporization against experiment | [tutorial](tutorials/water-model-validation.md) |
| `ion-nanoconfinement` | IonNet (arXiv:2304.04896) | Debye length, Poisson-Boltzmann in a charged slit, MD ion profiles as distributions, surrogate-vs-MD divergence | [tutorial](tutorials/ion-nanoconfinement.md) |
| `xc-functional-check` | Agent-guided XC functionals (arXiv:2611.13329) | Exact-constraint checks on exchange forms, per-dataset benchmark errors, normalized ratios to a baseline, split integrity | [tutorial](tutorials/xc-functional-check.md) |
| `phase-field` | Deep Learning Phase Segregation (arXiv:1803.08993) | Cahn-Hilliard phase segregation: spinodal check, simulation, morphology statistics, coarsening exponent, surrogate comparison | [tutorial](tutorials/phase-field.md) |
| `ionic-liquid-co2` | CO2 absorption in ionic liquids (arXiv:2210.01120) | Cation/anion parsing, solubility units, ion-grouped splits, fingerprint baselines, fragment effects | [tutorial](tutorials/ionic-liquid-co2.md) |
| `crystal-augmentation` | AugLiChem (arXiv:2111.15112) | Perturb, rotate, swap, translate, supercell and remove with lineage; structural checks; parent-level leakage audit | [tutorial](tutorials/crystal-augmentation.md) |
| `crystal-text` | Text to Band Gap (arXiv:2501.03456) | Template crystal descriptions for language models, target-leakage scan, token lengths | [tutorial](tutorials/crystal-text.md) |

## By the job to be done

**"Is this CIF sane before I relax it?"**
- `crystal-structure-tools validate` (distances, charge balance, density; exit code 1 on a hard failure).

**"Which alloy palette is worth trying?"**
- `alloy-design enumerate` with the Guo and Zhang-Yang rules, then `additive-manufacturing` for a printing window.

**"Are these MOFs porous enough?"**
- `mof-design analyze` (void fraction, LCD, PLD) and `materials-eval` for generator validity and novelty.

**"Polymers, membranes, nanopores."**
- `polymer-design` validates repeat units; `polymer-property-ml` prepares TransPolymer inputs, splits by polymer and sets baselines; `membrane-nanopore` carves graphene pores and checks hydrated-ion sieving.

**"Relax a structure or find an adsorption energy."**
- `mlip-relaxation` (the calculator is always named), `catalyst-adsorption` for slabs, sites and ranked energies; `simulation-input-lint` before a DFT or LAMMPS job.

**"Which surfaces suit ORR, NRR or CO2RR?"**
- `catalyst-adsorption` for the energies, then `catalyst-screening screen` with the reaction's windows; `suggest`, `modify` and `trial` for near misses.

**"Can I trust this adsorption-energy model?"**
- `adsorption-energy-ml`: OC20-style OOD splits, grouped baselines with EwT, feature importance and the energy-difference check.

**"Is my polymer MD run equilibrated, and is its Tg right?"**
- `polymer-design` for the unit, `polymer-md box`, `converge`, `tg`, `modulus`, `grade`.

**"Can this machine-learned force field run production MD?"**
- `mlff-md-stability`: errors, stability time, NVE drift, RDF error, force smoothness; `water-model-validation` when the system is water.

**"What is the thermal conductivity or interface conductance?"**
- `thermal-transport-md green-kubo`, `nemd`, `tbc` and `size`.

**"Is this new XC functional physically sound and actually better?"**
- `xc-functional-check constraints`, `splits`, `errors --baseline`.

**"Ions in a nanochannel, CO2 in an ionic liquid, phase separation."**
- `ion-nanoconfinement`, `ionic-liquid-co2`, `phase-field`.

**"I want more training data or a text model for crystals."**
- `crystal-augmentation` (with lineage and a leakage audit) and `crystal-text` (with a target-leakage scan).

**"Is my property model any good?"**
- `materials-data` for the task and a duplicate-label audit, `crystal-property-ml` for chemical-system splits and baselines, `materials-eval` for metrics.

**"What does the literature say?"**
- `materials-literature-rag` over your own PDFs, or its 43-paper reading list.

**"I need a whole project with a paper trail."**
- `materials-pipeline`: one candidates table, an append-only ledger, gate rules, a report.

## End-to-end pipelines

1. **Alloy to print.** `alloy-design enumerate` → `materials-eval` → `additive-manufacturing window` for a power and speed range.
2. **Crystal screening.** `crystal-structure-tools validate` → `mlip-relaxation relax` → `crystal-property-ml` or `materials-eval`.
3. **Catalyst surface.** `crystal-structure-tools` → `catalyst-adsorption slab` and `sites` → `energy` with a named calculator → `catalyst-screening screen` for the target reaction.
4. **MOF generator check.** `mof-design analyze` on each output → `materials-eval` for validity, uniqueness and novelty.
5. **Property model.** `materials-data` → `crystal-property-ml` (chemical-system split, leakage report, baselines) → `materials-eval`.
6. **Polymer model.** `polymer-design check` → `polymer-property-ml summary`, `split`, `augment` (training folds only), `audit` → `baseline` → TransPolymer on the same folds.
7. **Adsorption model.** `catalyst-adsorption` or OC20 data → `adsorption-energy-ml text-table` and `split` → `cv` and `importance` → the learned model → `delta`.

## A pattern shared across the skills
The model proposes; something deterministic checks. The check takes a different form in each skill:
- **crystal-structure-tools:** `validate` exits with code 1 on a hard failure, so an agent can branch on it.
- **mlip-relaxation:** every result names the calculator, and EMT is never presented as DFT.
- **crystal-property-ml:** chemical-system splits with a leakage report, and baselines to beat.
- **additive-manufacturing:** keyhole and lack-of-fusion flags beside every melt-pool number.
- **materials-pipeline:** gates are written as rules and logged in an append-only ledger.
- **catalyst-screening:** a missing descriptor fails the window, and every strain or dopant run is logged.
- **polymer-property-ml:** `audit` fails when a test polymer, in any spelling, sits in training.
- **polymer-md** and **mlff-md-stability:** a convergence gate and a collapse time, not a single number.
- **crystal-augmentation** and **crystal-text:** lineage and leakage audits that fail loudly.

When you add a skill to this library, keep this pattern: a deterministic check the agent can't talk its way past.

[← Back to the skills](index.md)
