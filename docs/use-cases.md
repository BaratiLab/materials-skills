# Use cases: Barati Farimani Lab research skills

10 skills in this library package Barati Farimani Lab papers as agent workflows. Each has a step-by-step tutorial with real outputs.

| Skill | Paper | Best for | Tutorial |
|---|---|---|---|
| `materials-literature-rag` | AMGPT (arXiv:2406.00031) · Material Database Agent (arXiv:2605.04278) | Page-cited answers from your own PDF library, plus the lab's materials reading list (33 papers) | [tutorial](tutorials/materials-literature-rag.md) |
| `crystal-structure-tools` | Materials Knowledge Navigation Agent (arXiv:2602.11123) | Parse CIFs with symmetry, validate distances, charge and density, build prototypes, space group | [tutorial](tutorials/crystal-structure-tools.md) |
| `alloy-design` | AlloyBERT (arXiv:2403.19783) | VEC, size mismatch, mixing entropy, melting point; Guo and Zhang-Yang phase rules; palette enumeration | [tutorial](tutorials/alloy-design.md) |
| `mof-design` | MOFGPT (arXiv:2506.00198) · MOFormer (arXiv:2210.14188) | Density, void fraction, largest cavity and pore-limiting diameter from a CIF | [tutorial](tutorials/mof-design.md) |
| `polymer-design` | Polymer-Agent (arXiv:2601.16376) | Validate repeat units, descriptors, capped oligomers | [tutorial](tutorials/polymer-design.md) |
| `membrane-nanopore` | RL for graphene nanopores (arXiv:2101.07399) | Carve graphene pores, effective diameter, hydrated-ion sieving, MD flux and rejection | [tutorial](tutorials/membrane-nanopore.md) |
| `mlip-relaxation` | DistMLIP (arXiv:2506.02023) | Relax and fit equations of state with EMT or MACE-MP-0, always naming the calculator | [tutorial](tutorials/mlip-relaxation.md) |
| `catalyst-adsorption` | Adsorb-Agent (arXiv:2410.16658) · Catalyst-Agent (arXiv:2603.01311) | Build slabs, enumerate top, bridge and hollow sites, relax and rank adsorption energies | [tutorial](tutorials/catalyst-adsorption.md) |
| `crystal-property-ml` | MatInformer (arXiv:2308.16259) · Crystal Twins (arXiv:2205.01893) | Magpie-style features, chemical-system splits, leakage report, baselines (mean, k-NN, ridge, forest) | [tutorial](tutorials/crystal-property-ml.md) |
| `additive-manufacturing` | Agentic AM alloy evaluation (arXiv:2510.02567) · MeltpoolNet (arXiv:2201.11662) | Rosenthal melt pool, keyhole and lack-of-fusion flags, power-speed windows, G-code lint | [tutorial](tutorials/additive-manufacturing.md) |

## By the job to be done

**"Is this CIF sane before I relax it?"**
- `crystal-structure-tools validate` (distances, charge balance, density; exit code 1 on a hard failure).

**"Which alloy palette is worth trying?"**
- `alloy-design enumerate` with the Guo and Zhang-Yang rules, then `additive-manufacturing` for a printing window.

**"Are these MOFs porous enough?"**
- `mof-design analyze` (void fraction, LCD, PLD) and `materials-eval` for generator validity and novelty.

**"Polymers, membranes, nanopores."**
- `polymer-design` validates repeat units; `membrane-nanopore` carves graphene pores and checks hydrated-ion sieving.

**"Relax a structure or find an adsorption energy."**
- `mlip-relaxation` (the calculator is always named), `catalyst-adsorption` for slabs, sites and ranked energies; `simulation-input-lint` before a DFT or LAMMPS job.

**"Is my property model any good?"**
- `materials-data` for the task and a duplicate-label audit, `crystal-property-ml` for chemical-system splits and baselines, `materials-eval` for metrics.

**"What does the literature say?"**
- `materials-literature-rag` over your own PDFs, or its 33-paper reading list.

**"I need a whole project with a paper trail."**
- `materials-pipeline`: one candidates table, an append-only ledger, gate rules, a report.

## End-to-end pipelines

1. **Alloy to print.** `alloy-design enumerate` → `materials-eval` → `additive-manufacturing window` for a power and speed range.
2. **Crystal screening.** `crystal-structure-tools validate` → `mlip-relaxation relax` → `crystal-property-ml` or `materials-eval`.
3. **Catalyst surface.** `crystal-structure-tools` → `catalyst-adsorption slab` and `sites` → `energy` with a named calculator.
4. **MOF generator check.** `mof-design analyze` on each output → `materials-eval` for validity, uniqueness and novelty.
5. **Property model.** `materials-data` → `crystal-property-ml` (chemical-system split, leakage report, baselines) → `materials-eval`.

## A pattern shared across the skills
The model proposes; something deterministic checks. The check takes a different form in each skill:
- **crystal-structure-tools:** `validate` exits with code 1 on a hard failure, so an agent can branch on it.
- **mlip-relaxation:** every result names the calculator, and EMT is never presented as DFT.
- **crystal-property-ml:** chemical-system splits with a leakage report, and baselines to beat.
- **additive-manufacturing:** keyhole and lack-of-fusion flags beside every melt-pool number.
- **materials-pipeline:** gates are written as rules and logged in an append-only ledger.

When you add a skill to this library, keep this pattern: a deterministic check the agent can't talk its way past.

[← Back to the skills](index.md)
