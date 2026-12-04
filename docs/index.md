<p align="center"><img src="img/banner.svg" alt="Materials Skills" width="100%"></p>

<video src="media/ms_full.mp4" poster="media/poster_full.jpg" controls playsinline preload="metadata" width="100%"></video>

**Watch:** a morning with the skills, then a tour of all 27 ([video page](videos.md))

# Materials Skills — Barati Farimani Lab, Carnegie Mellon University

Agent skills for materials discovery: crystals, alloys, polymers, molecular simulation, electronic structure, additive-manufacturing processes, catalyst surfaces and porous materials. Each skill packages instructions and tested scripts. The agent orchestrates and the tools compute. They work with Claude Code, Claude.ai, Cursor, Codex, Gemini CLI and other agents that follow the open Agent Skills format.

The skills answer two questions about every number: is the candidate worth keeping (**Discover**: `materials-pipeline` runs seven flows: crystal, alloy, process, catalyst, porous, polymer and solvent), and can the tool behind it be trusted (**Trust**: a ladder from simulation inputs through the DFT functional and the force field to the simulated properties, the data and the models). `python skills/materials-pipeline/scripts/pipeline.py stages` and `... checks` print both.

```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --all
```

🔬 marks skills that package a lab paper; their tutorial links open the step-by-step walkthrough.

### Discover: run the project and the data

The spine every flow shares: one candidates table, gates that record why each candidate was dropped, the data and the metrics.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/materials-pipeline.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-pipeline"><b><code>materials-pipeline</code></b></a></td><td>Start a project, collect outputs, gate candidates, advance stages, write the report</td><td>Orchestrates the skills below</td></tr>
<tr><td><img src="icons/materials-literature-rag.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-literature-rag"><b><code>materials-literature-rag</code></b></a> 🔬</td><td>Page-cited answers from your own PDF library, plus the lab&#x27;s materials reading list (43 papers)</td><td><a href="https://arxiv.org/abs/2406.00031">AMGPT</a> · <a href="https://arxiv.org/abs/2605.04278">Material Database Agent</a> · <a href="tutorials/materials-literature-rag.md">tutorial</a></td></tr>
<tr><td><img src="icons/materials-data.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-data"><b><code>materials-data</code></b></a></td><td>Matbench tasks, table summary, duplicate-label audit, element and value filters</td><td>Matbench benchmark (Dunn et al. 2020)</td></tr>
<tr><td><img src="icons/materials-eval.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-eval"><b><code>materials-eval</code></b></a></td><td>Metrics against the mean baseline, paired bootstrap, generator validity, uniqueness and novelty, CIF folders</td><td>Benchmark and generator metrics</td></tr>
</table>

### Discover: crystals, alloys and processing

The `crystal`, `alloy` and `process` flows: build and check structures, relax them, predict properties without leakage, and find a printing window.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/crystal-structure-tools.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-structure-tools"><b><code>crystal-structure-tools</code></b></a> 🔬</td><td>Parse CIFs with symmetry, validate distances, charge and density, build prototypes, space group</td><td><a href="https://arxiv.org/abs/2602.11123">Materials Knowledge Navigation Agent</a> · <a href="tutorials/crystal-structure-tools.md">tutorial</a></td></tr>
<tr><td><img src="icons/alloy-design.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/alloy-design"><b><code>alloy-design</code></b></a> 🔬</td><td>VEC, size mismatch, mixing entropy, melting point; Guo and Zhang-Yang phase rules; palette enumeration</td><td><a href="https://arxiv.org/abs/2403.19783">AlloyBERT</a> · <a href="tutorials/alloy-design.md">tutorial</a></td></tr>
<tr><td><img src="icons/mlip-relaxation.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/mlip-relaxation"><b><code>mlip-relaxation</code></b></a> 🔬</td><td>Relax and fit equations of state with EMT or MACE-MP-0, always naming the calculator</td><td><a href="https://arxiv.org/abs/2506.02023">DistMLIP</a> · <a href="tutorials/mlip-relaxation.md">tutorial</a></td></tr>
<tr><td><img src="icons/crystal-property-ml.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-property-ml"><b><code>crystal-property-ml</code></b></a> 🔬</td><td>Magpie-style features, chemical-system splits, leakage report, baselines (mean, k-NN, ridge, forest)</td><td><a href="https://arxiv.org/abs/2308.16259">MatInformer</a> · <a href="https://arxiv.org/abs/2205.01893">Crystal Twins</a> · <a href="tutorials/crystal-property-ml.md">tutorial</a></td></tr>
<tr><td><img src="icons/crystal-augmentation.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-augmentation"><b><code>crystal-augmentation</code></b></a> 🔬</td><td>Perturb, rotate, swap, translate, supercell and remove with lineage; structural checks; parent-level leakage audit</td><td><a href="https://arxiv.org/abs/2111.15112">AugLiChem</a> · <a href="tutorials/crystal-augmentation.md">tutorial</a></td></tr>
<tr><td><img src="icons/crystal-text.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-text"><b><code>crystal-text</code></b></a> 🔬</td><td>Template crystal descriptions for language models, target-leakage scan, token lengths</td><td><a href="https://arxiv.org/abs/2501.03456">Text to Band Gap</a> · <a href="tutorials/crystal-text.md">tutorial</a></td></tr>
<tr><td><img src="icons/additive-manufacturing.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/additive-manufacturing"><b><code>additive-manufacturing</code></b></a> 🔬</td><td>Rosenthal melt pool, keyhole and lack-of-fusion flags, power-speed windows, G-code lint</td><td><a href="https://arxiv.org/abs/2510.02567">Agentic AM alloy evaluation</a> · <a href="https://arxiv.org/abs/2201.11662">MeltpoolNet</a> · <a href="tutorials/additive-manufacturing.md">tutorial</a></td></tr>
</table>

### Discover: catalysts

The `catalyst` flow: build the surface, compute or predict adsorption energies, then screen them against the reaction's windows.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/catalyst-adsorption.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/catalyst-adsorption"><b><code>catalyst-adsorption</code></b></a> 🔬</td><td>Build slabs, enumerate top, bridge and hollow sites, relax and rank adsorption energies</td><td><a href="https://arxiv.org/abs/2410.16658">Adsorb-Agent</a> · <a href="https://arxiv.org/abs/2603.01311">Catalyst-Agent</a> · <a href="tutorials/catalyst-adsorption.md">tutorial</a></td></tr>
<tr><td><img src="icons/adsorption-energy-ml.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/adsorption-energy-ml"><b><code>adsorption-energy-ml</code></b></a> 🔬</td><td>CatBERTa-style text, OC20-style out-of-distribution splits, named site and adsorbate features, grouped baselines with EwT, feature importance, energy-difference check</td><td><a href="https://arxiv.org/abs/2309.00563">CatBERTa</a> · <a href="https://arxiv.org/abs/2401.07408">Multimodal adsorption</a> · <a href="https://arxiv.org/abs/2405.20397">Explainable adsorption</a> · <a href="tutorials/adsorption-energy-ml.md">tutorial</a></td></tr>
<tr><td><img src="icons/catalyst-screening.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/catalyst-screening"><b><code>catalyst-screening</code></b></a> 🔬</td><td>ORR, NRR, CO2RR and HER descriptor windows per facet, ORR limiting potential, strain and dopant nudges with a trial log</td><td><a href="https://arxiv.org/abs/2603.01311">Catalyst-Agent</a> · <a href="tutorials/catalyst-screening.md">tutorial</a></td></tr>
</table>

### Discover: porous materials, membranes and ions

The `porous` flow: pore geometry, sieving by hydrated size, and ions in charged channels.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/mof-design.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/mof-design"><b><code>mof-design</code></b></a> 🔬</td><td>Density, void fraction, largest cavity and pore-limiting diameter from a CIF</td><td><a href="https://arxiv.org/abs/2506.00198">MOFGPT</a> · <a href="https://arxiv.org/abs/2210.14188">MOFormer</a> · <a href="tutorials/mof-design.md">tutorial</a></td></tr>
<tr><td><img src="icons/membrane-nanopore.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/membrane-nanopore"><b><code>membrane-nanopore</code></b></a> 🔬</td><td>Carve graphene pores, effective diameter, hydrated-ion sieving, MD flux and rejection</td><td><a href="https://arxiv.org/abs/2101.07399">RL for graphene nanopores</a> · <a href="tutorials/membrane-nanopore.md">tutorial</a></td></tr>
<tr><td><img src="icons/ion-nanoconfinement.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/ion-nanoconfinement"><b><code>ion-nanoconfinement</code></b></a> 🔬</td><td>Debye length, Poisson-Boltzmann in a charged slit, MD ion profiles as distributions, surrogate-vs-MD divergence</td><td><a href="https://arxiv.org/abs/2304.04896">IonNet</a> · <a href="tutorials/ion-nanoconfinement.md">tutorial</a></td></tr>
</table>

### Discover: polymers and CO2 solvents

The `polymer` flow (repeat unit, prediction, then MD) and the `solvent` flow for ionic liquids.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/polymer-design.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-design"><b><code>polymer-design</code></b></a> 🔬</td><td>Validate repeat units, descriptors, capped oligomers</td><td><a href="https://arxiv.org/abs/2601.16376">Polymer-Agent</a> · <a href="tutorials/polymer-design.md">tutorial</a></td></tr>
<tr><td><img src="icons/polymer-property-ml.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-property-ml"><b><code>polymer-property-ml</code></b></a> 🔬</td><td>TransPolymer inputs: chemistry-aware tokens, &#x27;SMILES$descriptor&#x27; sequences, atom-rotation augmentation, polymer-grouped splits, leakage audit, fingerprint baselines</td><td><a href="https://arxiv.org/abs/2209.01307">TransPolymer</a> · <a href="tutorials/polymer-property-ml.md">tutorial</a></td></tr>
<tr><td><img src="icons/polymer-md.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-md"><b><code>polymer-md</code></b></a> 🔬</td><td>Cell size for a target density, convergence gate, Tg from a cooling scan, bulk modulus, grading against references</td><td><a href="https://arxiv.org/abs/2604.02537">PolyJarvis</a> · <a href="tutorials/polymer-md.md">tutorial</a></td></tr>
<tr><td><img src="icons/ionic-liquid-co2.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/ionic-liquid-co2"><b><code>ionic-liquid-co2</code></b></a> 🔬</td><td>Cation/anion parsing, solubility units, ion-grouped splits, fingerprint baselines, fragment effects</td><td><a href="https://arxiv.org/abs/2210.01120">CO2 in ionic liquids</a> · <a href="tutorials/ionic-liquid-co2.md">tutorial</a></td></tr>
</table>

### Trust: checking the simulator

The lower rungs of the trust ladder: are the inputs, the functional, the force field and the simulated properties right before any number is believed?

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/simulation-input-lint.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/simulation-input-lint"><b><code>simulation-input-lint</code></b></a></td><td>Lint INCAR, KPOINTS, POSCAR and LAMMPS inputs; first converged value of a convergence series</td><td>LLM agents for DFT and MD inputs</td></tr>
<tr><td><img src="icons/xc-functional-check.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/xc-functional-check"><b><code>xc-functional-check</code></b></a> 🔬</td><td>Exact-constraint checks on exchange forms, per-dataset benchmark errors, normalized ratios to a baseline, split integrity</td><td><a href="https://arxiv.org/abs/2611.13329">Agent-discovered XC functionals</a> · <a href="tutorials/xc-functional-check.md">tutorial</a></td></tr>
<tr><td><img src="icons/mlff-md-stability.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/mlff-md-stability"><b><code>mlff-md-stability</code></b></a> 🔬</td><td>Force-field accuracy plus MD stability time, NVE drift, RDF error and force smoothness</td><td><a href="https://arxiv.org/abs/2506.14850">Beyond Force Metrics</a> · <a href="https://arxiv.org/abs/2303.02216">Denoise pretraining</a> · <a href="https://arxiv.org/abs/2402.15921">Masked pretraining</a> · <a href="https://arxiv.org/abs/2112.03383">GAMD</a> · <a href="tutorials/mlff-md-stability.md">tutorial</a></td></tr>
<tr><td><img src="icons/water-model-validation.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/water-model-validation"><b><code>water-model-validation</code></b></a> 🔬</td><td>Density, compressibility, expansion, finite-size-corrected diffusion and heat of vaporization against experiment</td><td><a href="https://github.com/BaratiLab/Single-Site-Water-AI-Agents">Single-site water agents</a> · <a href="tutorials/water-model-validation.md">tutorial</a></td></tr>
<tr><td><img src="icons/thermal-transport-md.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/thermal-transport-md"><b><code>thermal-transport-md</code></b></a> 🔬</td><td>Green-Kubo and NEMD thermal conductivity, interface conductance, size extrapolation, unit conversion</td><td><a href="https://arxiv.org/abs/1811.07336">MoS2 potentials</a> · <a href="https://arxiv.org/abs/2007.05032">Supported MoS2</a> · <a href="https://arxiv.org/abs/1901.02447">MoS2 interfaces</a> · <a href="tutorials/thermal-transport-md.md">tutorial</a></td></tr>
<tr><td><img src="icons/phase-field.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/phase-field"><b><code>phase-field</code></b></a> 🔬</td><td>Cahn-Hilliard phase segregation: spinodal check, simulation, morphology statistics, coarsening exponent, surrogate comparison</td><td><a href="https://arxiv.org/abs/1803.08993">Deep learning phase segregation</a> · <a href="tutorials/phase-field.md">tutorial</a></td></tr>
</table>

## Research skills (from lab papers)
[Use cases and pipelines](use-cases.md)

- [AMGPT and the Material Database Agent (page-cited answers from your papers)](tutorials/materials-literature-rag.md)
- [Materials Knowledge Navigation Agent (structures an agent can trust)](tutorials/crystal-structure-tools.md)
- [AlloyBERT (descriptors and phase rules for alloy palettes)](tutorials/alloy-design.md)
- [MOFGPT and MOFormer (geometric descriptors for frameworks)](tutorials/mof-design.md)
- [Polymer-Agent (repeat units an agent can trust)](tutorials/polymer-design.md)
- [TransPolymer (polymer sequences, grouped splits and baselines)](tutorials/polymer-property-ml.md)
- [Deep reinforcement learning for graphene nanopores (geometry and sieving)](tutorials/membrane-nanopore.md)
- [DistMLIP (relaxation with a named calculator)](tutorials/mlip-relaxation.md)
- [Adsorb-Agent and Catalyst-Agent (adsorption sites and energies)](tutorials/catalyst-adsorption.md)
- [Catalyst-Agent (reaction windows, limiting potentials and modification trials)](tutorials/catalyst-screening.md)
- [CatBERTa, multimodal and explainable adsorption models (text, splits, baselines)](tutorials/adsorption-energy-ml.md)
- [MatInformer and Crystal Twins (leakage-free baselines for crystal properties)](tutorials/crystal-property-ml.md)
- [Agentic AM alloy evaluation and MeltpoolNet (process windows from power and speed)](tutorials/additive-manufacturing.md)

- [PolyJarvis (amorphous polymer MD: cell, convergence, Tg, modulus)](tutorials/polymer-md.md)
- [Beyond Force Metrics (force fields judged by MD stability)](tutorials/mlff-md-stability.md)
- [MoS2 thermal transport (Green-Kubo, NEMD, interface conductance)](tutorials/thermal-transport-md.md)
- [Agentic water models (validation against experiment)](tutorials/water-model-validation.md)
- [IonNet (ions in charged nanochannels)](tutorials/ion-nanoconfinement.md)
- [Agent-discovered XC functionals (constraints and benchmark errors)](tutorials/xc-functional-check.md)
- [Deep learning phase segregation (Cahn-Hilliard statistics)](tutorials/phase-field.md)
- [CO2 in ionic liquids (ion-grouped splits and baselines)](tutorials/ionic-liquid-co2.md)
- [AugLiChem (crystal augmentation without leakage)](tutorials/crystal-augmentation.md)
- [Text to Band Gap (crystal descriptions without leakage)](tutorials/crystal-text.md)

## Core skills
`materials-pipeline`, `materials-data`, `materials-eval`, `simulation-input-lint`. See the [repository README](https://github.com/BaratiLab/materials-skills/blob/main/README.md) for what each does.

## Writing your own skill
See [CONTRIBUTING.md](https://github.com/BaratiLab/materials-skills/blob/main/CONTRIBUTING.md).
