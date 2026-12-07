<p align="center"><img src="docs/img/banner.svg" alt="Materials Skills: 29 agent skills" width="100%"></p>

<p align="center"><a href="docs/videos.md"><img src="docs/media/preview_full.gif" width="100%" alt="Video: a cartoon morning of six tasks, then a tour of the discovery flows, the trust ladder and all 29 skills"></a></p>
<p align="center"><b><a href="docs/videos.md">▶ Watch the video (2:15)</a></b>: a cartoon morning of six tasks asked by voice and text, then a tour of the library.<br><sub>Preview runs at 4× speed. <a href="docs/media/ms_full.mp4">Full MP4</a>.</sub></p>

<p align="center">
<a href="docs/index.md"><b>Tutorials</b></a> ·
<a href="docs/videos.md">Video</a> ·
<a href="#install">Install</a> ·
<a href="#what-do-you-want-to-do">What do you want to do?</a> ·
<a href="#whats-inside">All 29 skills</a> ·
<a href="docs/use-cases.md">Which skill do I need?</a>
</p>

**Materials Skills** gives an AI agent the working habits of a materials scientist. Tell it what you want to find and it runs the real calculations, checks the results and keeps a record of why each candidate was kept or dropped. It covers jobs such as:
- finding alloys that form a single phase, and the settings to print them;
- checking whether a predicted crystal is stable or will decompose;
- screening catalyst surfaces for CO2 reduction;
- measuring the pores of a MOF, or choosing a nanopore that blocks an ion;
- judging whether a force field, functional or water model can be trusted.

Each skill is a folder with instructions the agent follows and **tested scripts that do the numbers**: the agent orchestrates, the scripts compute, and every result comes with the check behind it. The skills come from the [Barati Farimani Lab](https://github.com/BaratiLab) at Carnegie Mellon University: **23 of the 29 (🔬)** package lab papers, and every skill has a step-by-step tutorial. They follow the open [Agent Skills](https://skills.sh) format, so they work with Claude Code, Claude.ai, Cursor, Codex, Gemini CLI and any agent that reads it.

### How it works

| ① Install | ② Ask in plain language | ③ Get checked results |
|---|---|---|
| `npx skills add BaratiLab/materials-skills --all` | *"Which equimolar alloys from Co, Cr, Fe, Mn, Ni and Cu should form a single fcc phase?"* | The agent picks the skill, runs its scripts and reports the numbers with the check behind them. A project keeps a ledger of every candidate. |

## What do you want to do?

| I want to... | Use |
|---|---|
| keep a whole project organised, with a reason for every dropped candidate | [`materials-pipeline`](skills/materials-pipeline) |
| find what the literature says, with page citations from my own PDFs | [`materials-literature-rag`](skills/materials-literature-rag) |
| check a crystal structure is physically sane, or build a prototype | [`crystal-structure-tools`](skills/crystal-structure-tools) |
| relax a structure and compare with experiment | [`mlip-relaxation`](skills/mlip-relaxation) |
| know whether a predicted crystal is stable or will decompose | [`phase-stability`](skills/phase-stability) |
| predict a property without leaking test data into training | [`crystal-property-ml`](skills/crystal-property-ml), [`materials-eval`](skills/materials-eval) |
| find alloys that form one phase, and settings that print them | [`alloy-design`](skills/alloy-design), [`additive-manufacturing`](skills/additive-manufacturing) |
| rank catalyst surfaces for ORR, NRR, CO2RR or HER | [`catalyst-adsorption`](skills/catalyst-adsorption), [`catalyst-screening`](skills/catalyst-screening) |
| measure the pores of a MOF | [`mof-design`](skills/mof-design) |
| pick a nanopore that passes water and blocks an ion | [`membrane-nanopore`](skills/membrane-nanopore), [`ion-nanoconfinement`](skills/ion-nanoconfinement) |
| design a polymer and check its MD run | [`polymer-design`](skills/polymer-design), [`polymer-md`](skills/polymer-md) |
| compare ionic liquids for CO2 capture | [`ionic-liquid-co2`](skills/ionic-liquid-co2) |
| choose what to compute or make next | [`candidate-selection`](skills/candidate-selection) |
| trust (or not) a force field, functional or water model | [`mlff-md-stability`](skills/mlff-md-stability), [`xc-functional-check`](skills/xc-functional-check), [`water-model-validation`](skills/water-model-validation) |
| lint DFT, LAMMPS or G-code inputs before they run | [`simulation-input-lint`](skills/simulation-input-lint) |

More questions, with the exact commands, are in [Which skill do I need?](docs/use-cases.md).

## What's inside

🔬 marks skills that package a lab paper. Every skill's tutorial link opens a step-by-step walkthrough; the six workflow skills have no paper, and their tutorials say what their inputs are.

### Discover: run the project and the data

Used by every flow: the project tracker, the literature, the data, the metrics and the choice of what to run next.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/materials-pipeline.svg" width="80" alt=""></td><td><a href="skills/materials-pipeline"><b><code>materials-pipeline</code></b></a></td><td>Start a project, collect outputs, gate candidates, advance stages, write the report</td><td>Orchestrates the skills below · <a href="docs/tutorials/materials-pipeline.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/materials-literature-rag.svg" width="80" alt=""></td><td><a href="skills/materials-literature-rag"><b><code>materials-literature-rag</code></b></a> 🔬</td><td>Page-cited answers from your own PDF library, plus the lab&#x27;s materials reading list (43 papers)</td><td><a href="https://arxiv.org/abs/2406.00031">AMGPT</a> · <a href="https://arxiv.org/abs/2605.04278">Material Database Agent</a> · <a href="docs/tutorials/materials-literature-rag.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/materials-data.svg" width="80" alt=""></td><td><a href="skills/materials-data"><b><code>materials-data</code></b></a></td><td>Matbench tasks, table summary, duplicate-label audit, element and value filters</td><td>Matbench benchmark (Dunn et al. 2020) · <a href="docs/tutorials/materials-data.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/materials-eval.svg" width="80" alt=""></td><td><a href="skills/materials-eval"><b><code>materials-eval</code></b></a></td><td>Metrics against the mean baseline, paired bootstrap, generator validity, uniqueness and novelty, CIF folders</td><td>Benchmark and generator metrics · <a href="docs/tutorials/materials-eval.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/candidate-selection.svg" width="80" alt=""></td><td><a href="skills/candidate-selection"><b><code>candidate-selection</code></b></a></td><td>Pareto fronts and a diverse, uncertainty-aware batch of k to compute or make next</td><td>Choosing the next batch · <a href="docs/tutorials/candidate-selection.md">tutorial</a></td></tr>
</table>

### Discover: crystals, alloys and processing

The `crystal`, `alloy` and `process` flows: build and check structures, relax them, test their stability against competing phases, predict properties without leakage, and find a printing window.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/crystal-structure-tools.svg" width="80" alt=""></td><td><a href="skills/crystal-structure-tools"><b><code>crystal-structure-tools</code></b></a> 🔬</td><td>Parse CIFs with symmetry, validate distances, charge and density, build prototypes, space group</td><td><a href="https://arxiv.org/abs/2602.11123">Materials Knowledge Navigation Agent</a> · <a href="docs/tutorials/crystal-structure-tools.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/alloy-design.svg" width="80" alt=""></td><td><a href="skills/alloy-design"><b><code>alloy-design</code></b></a> 🔬</td><td>VEC, size mismatch, mixing entropy, melting point; Guo and Zhang-Yang phase rules; palette enumeration</td><td><a href="https://arxiv.org/abs/2403.19783">AlloyBERT</a> · <a href="docs/tutorials/alloy-design.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/mlip-relaxation.svg" width="80" alt=""></td><td><a href="skills/mlip-relaxation"><b><code>mlip-relaxation</code></b></a> 🔬</td><td>Relax and fit equations of state with EMT or MACE-MP-0, always naming the calculator</td><td><a href="https://arxiv.org/abs/2506.02023">DistMLIP</a> · <a href="docs/tutorials/mlip-relaxation.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/crystal-property-ml.svg" width="80" alt=""></td><td><a href="skills/crystal-property-ml"><b><code>crystal-property-ml</code></b></a> 🔬</td><td>Magpie-style features, chemical-system splits, leakage report, baselines (mean, k-NN, ridge, forest)</td><td><a href="https://arxiv.org/abs/2308.16259">MatInformer</a> · <a href="https://arxiv.org/abs/2205.01893">Crystal Twins</a> · <a href="docs/tutorials/crystal-property-ml.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/crystal-augmentation.svg" width="80" alt=""></td><td><a href="skills/crystal-augmentation"><b><code>crystal-augmentation</code></b></a> 🔬</td><td>Perturb, rotate, swap, translate, supercell and remove with lineage; structural checks; parent-level leakage audit</td><td><a href="https://arxiv.org/abs/2111.15112">AugLiChem</a> · <a href="docs/tutorials/crystal-augmentation.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/crystal-text.svg" width="80" alt=""></td><td><a href="skills/crystal-text"><b><code>crystal-text</code></b></a> 🔬</td><td>Template crystal descriptions for language models, target-leakage scan, token lengths</td><td><a href="https://arxiv.org/abs/2501.03456">Text to Band Gap</a> · <a href="docs/tutorials/crystal-text.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/additive-manufacturing.svg" width="80" alt=""></td><td><a href="skills/additive-manufacturing"><b><code>additive-manufacturing</code></b></a> 🔬</td><td>Rosenthal melt pool, keyhole and lack-of-fusion flags, power-speed windows, G-code lint</td><td><a href="https://arxiv.org/abs/2510.02567">Agentic AM alloy evaluation</a> · <a href="https://arxiv.org/abs/2201.11662">MeltpoolNet</a> · <a href="docs/tutorials/additive-manufacturing.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/phase-stability.svg" width="80" alt=""></td><td><a href="skills/phase-stability"><b><code>phase-stability</code></b></a></td><td>Formation energy and energy above the convex hull from your own energies, with the decomposition</td><td>Thermodynamic stability filter · <a href="docs/tutorials/phase-stability.md">tutorial</a></td></tr>
</table>

### Discover: catalysts

The `catalyst` flow: build the surface, compute or predict adsorption energies, then screen them against the reaction's windows.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/catalyst-adsorption.svg" width="80" alt=""></td><td><a href="skills/catalyst-adsorption"><b><code>catalyst-adsorption</code></b></a> 🔬</td><td>Build slabs, enumerate top, bridge and hollow sites, relax and rank adsorption energies</td><td><a href="https://arxiv.org/abs/2410.16658">Adsorb-Agent</a> · <a href="https://arxiv.org/abs/2603.01311">Catalyst-Agent</a> · <a href="docs/tutorials/catalyst-adsorption.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/adsorption-energy-ml.svg" width="80" alt=""></td><td><a href="skills/adsorption-energy-ml"><b><code>adsorption-energy-ml</code></b></a> 🔬</td><td>CatBERTa-style text, OC20-style out-of-distribution splits, named site and adsorbate features, grouped baselines with EwT, feature importance, energy-difference check</td><td><a href="https://arxiv.org/abs/2309.00563">CatBERTa</a> · <a href="https://arxiv.org/abs/2401.07408">Multimodal adsorption</a> · <a href="https://arxiv.org/abs/2405.20397">Explainable adsorption</a> · <a href="docs/tutorials/adsorption-energy-ml.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/catalyst-screening.svg" width="80" alt=""></td><td><a href="skills/catalyst-screening"><b><code>catalyst-screening</code></b></a> 🔬</td><td>ORR, NRR, CO2RR and HER descriptor windows per facet, ORR limiting potential, strain and dopant nudges with a trial log</td><td><a href="https://arxiv.org/abs/2603.01311">Catalyst-Agent</a> · <a href="docs/tutorials/catalyst-screening.md">tutorial</a></td></tr>
</table>

### Discover: porous materials, membranes and ions

The `framework` flow (pore geometry of MOFs) and the `membrane` flow (sieving by hydrated size, and ions in charged channels).

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/mof-design.svg" width="80" alt=""></td><td><a href="skills/mof-design"><b><code>mof-design</code></b></a> 🔬</td><td>Density, void fraction, largest cavity and pore-limiting diameter from a CIF</td><td><a href="https://arxiv.org/abs/2506.00198">MOFGPT</a> · <a href="https://arxiv.org/abs/2210.14188">MOFormer</a> · <a href="docs/tutorials/mof-design.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/membrane-nanopore.svg" width="80" alt=""></td><td><a href="skills/membrane-nanopore"><b><code>membrane-nanopore</code></b></a> 🔬</td><td>Carve graphene pores, effective diameter, hydrated-ion sieving, MD flux and rejection</td><td><a href="https://arxiv.org/abs/2101.07399">RL for graphene nanopores</a> · <a href="docs/tutorials/membrane-nanopore.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/ion-nanoconfinement.svg" width="80" alt=""></td><td><a href="skills/ion-nanoconfinement"><b><code>ion-nanoconfinement</code></b></a> 🔬</td><td>Debye length, Poisson-Boltzmann in a charged slit, MD ion profiles as distributions, surrogate-vs-MD divergence</td><td><a href="https://arxiv.org/abs/2304.04896">IonNet</a> · <a href="docs/tutorials/ion-nanoconfinement.md">tutorial</a></td></tr>
</table>

### Discover: polymers and CO2 solvents

The `polymer` flow (repeat unit, prediction, then MD) and the `solvent` flow for ionic liquids.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/polymer-design.svg" width="80" alt=""></td><td><a href="skills/polymer-design"><b><code>polymer-design</code></b></a> 🔬</td><td>Validate repeat units, descriptors, capped oligomers</td><td><a href="https://arxiv.org/abs/2601.16376">Polymer-Agent</a> · <a href="docs/tutorials/polymer-design.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/polymer-property-ml.svg" width="80" alt=""></td><td><a href="skills/polymer-property-ml"><b><code>polymer-property-ml</code></b></a> 🔬</td><td>TransPolymer inputs: chemistry-aware tokens, &#x27;SMILES$descriptor&#x27; sequences, atom-rotation augmentation, polymer-grouped splits, leakage audit, fingerprint baselines</td><td><a href="https://arxiv.org/abs/2209.01307">TransPolymer</a> · <a href="docs/tutorials/polymer-property-ml.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/polymer-md.svg" width="80" alt=""></td><td><a href="skills/polymer-md"><b><code>polymer-md</code></b></a> 🔬</td><td>Cell size for a target density, convergence gate, Tg from a cooling scan, bulk modulus, grading against references</td><td><a href="https://arxiv.org/abs/2604.02537">PolyJarvis</a> · <a href="docs/tutorials/polymer-md.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/ionic-liquid-co2.svg" width="80" alt=""></td><td><a href="skills/ionic-liquid-co2"><b><code>ionic-liquid-co2</code></b></a> 🔬</td><td>Cation/anion parsing, solubility units, ion-grouped splits, fingerprint baselines, fragment effects</td><td><a href="https://arxiv.org/abs/2210.01120">CO2 in ionic liquids</a> · <a href="docs/tutorials/ionic-liquid-co2.md">tutorial</a></td></tr>
</table>

### Trust: checking the simulator

The `simulator` flow and the lower rungs of the trust ladder: inputs, functional, force field and simulated properties. The data and models rungs are covered by skills listed above.

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/simulation-input-lint.svg" width="80" alt=""></td><td><a href="skills/simulation-input-lint"><b><code>simulation-input-lint</code></b></a></td><td>Lint INCAR, KPOINTS, POSCAR and LAMMPS inputs; first converged value of a convergence series</td><td>LLM agents for DFT and MD inputs · <a href="docs/tutorials/simulation-input-lint.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/xc-functional-check.svg" width="80" alt=""></td><td><a href="skills/xc-functional-check"><b><code>xc-functional-check</code></b></a> 🔬</td><td>Exact-constraint checks on exchange forms, per-dataset benchmark errors, normalized ratios to a baseline, split integrity</td><td><a href="https://arxiv.org/abs/2611.13329">Agent-discovered XC functionals</a> · <a href="docs/tutorials/xc-functional-check.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/mlff-md-stability.svg" width="80" alt=""></td><td><a href="skills/mlff-md-stability"><b><code>mlff-md-stability</code></b></a> 🔬</td><td>Force-field accuracy plus MD stability time, NVE drift, RDF error and force smoothness</td><td><a href="https://arxiv.org/abs/2506.14850">Beyond Force Metrics</a> · <a href="https://arxiv.org/abs/2303.02216">Denoise pretraining</a> · <a href="https://arxiv.org/abs/2402.15921">Masked pretraining</a> · <a href="https://arxiv.org/abs/2112.03383">GAMD</a> · <a href="docs/tutorials/mlff-md-stability.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/water-model-validation.svg" width="80" alt=""></td><td><a href="skills/water-model-validation"><b><code>water-model-validation</code></b></a> 🔬</td><td>Density, compressibility, expansion, finite-size-corrected diffusion and heat of vaporization against experiment</td><td><a href="https://github.com/BaratiLab/Single-Site-Water-AI-Agents">Single-site water agents</a> · <a href="docs/tutorials/water-model-validation.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/thermal-transport-md.svg" width="80" alt=""></td><td><a href="skills/thermal-transport-md"><b><code>thermal-transport-md</code></b></a> 🔬</td><td>Green-Kubo and NEMD thermal conductivity, interface conductance, size extrapolation, unit conversion</td><td><a href="https://arxiv.org/abs/1811.07336">MoS2 potentials</a> · <a href="https://arxiv.org/abs/2007.05032">Supported MoS2</a> · <a href="https://arxiv.org/abs/1901.02447">MoS2 interfaces</a> · <a href="docs/tutorials/thermal-transport-md.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/phase-field.svg" width="80" alt=""></td><td><a href="skills/phase-field"><b><code>phase-field</code></b></a> 🔬</td><td>Cahn-Hilliard phase segregation: spinodal check, simulation, morphology statistics, coarsening exponent, surrogate comparison</td><td><a href="https://arxiv.org/abs/1803.08993">Deep learning phase segregation</a> · <a href="docs/tutorials/phase-field.md">tutorial</a></td></tr>
</table>

## Install

You need Python 3. Some skills use extra packages; they tell you which one if it is missing ([details](docs/dependencies.md)).

```bash
# Every skill
npx skills add BaratiLab/materials-skills --all

# Pick skills interactively, or see what is inside without installing
npx skills add BaratiLab/materials-skills
npx skills add BaratiLab/materials-skills --list

# One or a few skills
npx skills add BaratiLab/materials-skills --skill alloy-design --skill catalyst-screening
```

To install a whole group from [What's inside](#whats-inside), name its skills:

```bash
# Run the project and the data
npx skills add BaratiLab/materials-skills --skill materials-pipeline --skill materials-literature-rag --skill materials-data --skill materials-eval --skill candidate-selection
# Crystals, alloys and processing
npx skills add BaratiLab/materials-skills --skill crystal-structure-tools --skill alloy-design --skill mlip-relaxation --skill crystal-property-ml --skill crystal-augmentation --skill crystal-text --skill additive-manufacturing --skill phase-stability
# Catalysts
npx skills add BaratiLab/materials-skills --skill catalyst-adsorption --skill adsorption-energy-ml --skill catalyst-screening
# Porous materials, membranes and ions
npx skills add BaratiLab/materials-skills --skill mof-design --skill membrane-nanopore --skill ion-nanoconfinement
# Polymers and CO2 solvents
npx skills add BaratiLab/materials-skills --skill polymer-design --skill polymer-property-ml --skill polymer-md --skill ionic-liquid-co2
# Checking the simulator
npx skills add BaratiLab/materials-skills --skill simulation-input-lint --skill xc-functional-check --skill mlff-md-stability --skill water-model-validation --skill thermal-transport-md --skill phase-field
```

**Or try one without an agent**

```bash
python skills/alloy-design/scripts/alloy.py descriptors CoCrFeMnNi             # VEC, size mismatch, mixing entropy, phase rules
python skills/catalyst-screening/scripts/screen.py orr --g-oh 0.8              # ORR limiting potential and overpotential
python skills/xc-functional-check/scripts/xc.py constraints --form revpbe      # revPBE breaks the Lieb-Oxford bound at s = 3.22
python skills/water-model-validation/scripts/water.py reference                # experimental water properties at 298.15 K, with sources
```

## How the skills fit together

Every number in a materials project raises two questions: **is this candidate worth keeping**, and **can the tool that produced the number be trusted**. The skills split along those two questions.

**Discover** finds the candidates. [`materials-pipeline`](skills/materials-pipeline) runs a project through one of eight discovery flows. It keeps one candidates table and an append-only ledger, and collects each skill's JSON or CSV output into the table. It applies gate rules such as `vec<6.87`, where a missing value fails the gate. It also says which skill runs next and writes the report.

```
crystal    scope -> generate -> triage -> relax -> stability -> predict -> select -> report
alloy      scope -> generate -> triage -> predict -> process -> select -> report
process    scope -> generate -> triage -> validate -> select -> report
catalyst   scope -> generate -> relax -> adsorb -> screen -> validate -> select -> report
framework  scope -> generate -> triage -> pores -> validate -> select -> report
membrane   scope -> generate -> sieve -> channel -> validate -> select -> report
polymer    scope -> generate -> triage -> predict -> simulate -> select -> report
solvent    scope -> generate -> triage -> predict -> select -> report
```

Every discovery flow ends the same way: `select` ranks the survivors on every objective and picks the next batch to compute or make (`candidate-selection`), so a flow ends in a decision, not only a table. The `crystal` flow also has a `stability` stage (`phase-stability`: energy above the convex hull) so that a candidate is not ranked before it is checked against the phases it could decompose into. The hull is only as complete as the competing phases you supply, and stability is not synthesizability; the skill says both.

`pipeline.py stages <flow>` names the skill that runs each stage. In the catalyst flow, for example:
- `catalyst-adsorption` computes adsorption energies, or `adsorption-energy-ml` predicts them.
- `catalyst-screening` then holds them against the reaction's windows.

**Trust** checks the tools behind the numbers, from the bottom up. `pipeline.py checks` prints this ladder:

```
models                materials-eval, crystal-property-ml, crystal-text, adsorption-energy-ml, polymer-property-ml, ionic-liquid-co2
data                  materials-data, crystal-augmentation
simulated properties  water-model-validation, thermal-transport-md, ion-nanoconfinement, polymer-md, phase-field
force field           mlff-md-stability, mlip-relaxation
functional            xc-functional-check
inputs                simulation-input-lint
```

The `simulator` flow walks the same rungs for someone building or choosing a simulator, so those skills have an entry point too:

```
simulator  scope -> inputs -> functional -> forcefield -> properties -> report
```

The rungs run from the physics up to the statistics. A simulated property is only as good as the force field behind it. A machine-learned force field is only as good as its MD stability and the functional its training data came from. A model trained on simulated labels inherits every rung below it, and is still only as good as the split it was scored on. Five of the models-rung skills (`crystal-text`, `crystal-augmentation`, `adsorption-energy-ml`, `polymer-property-ml`, `ionic-liquid-co2`) share one pattern: prepare the data for the representation, split by the group the model will meet as new (chemical system, polymer, ion, surface), score against a baseline, and audit for leakage. When a rung is skipped, the report should list it as a caveat.

The lab's papers cover both halves:
- **Discover:** models and agents that propose crystals, alloys, polymers, catalysts and frameworks.
- **Trust:** work on whether functionals, force fields, water models and MD measurements hold up.

Every skill in this repo sits in a flow, on the ladder, or both, and a test enforces this.

<p align="center"><img src="docs/img/fig_pipeline.png" alt="Crystal flow on 23 cubic binaries: 23 candidates through triage and relaxation, 4 after the prediction gate; predicted against experimental gaps for the 8 labelled ones" width="85%"></p>

<details>
<summary><b>Real results</b>: numbers the skills produced on real inputs (click to expand)</summary>

Everything below was produced by the skills' own commands, grouped as in [What's inside](#whats-inside). `experiments/*.sh` chains the commands ([how to re-run](experiments/README.md)), and the outputs are in `docs/results/`. What these results do not show is listed under [What these skills do not do](#what-these-skills-do-not-do).

| Area | Check | Result |
|---|---|---|
| Crystals | Matbench `expt_gap` (4604 compounds), mean-baseline MAE | 1.143 eV, matching the published dummy baseline (1.144) |
| Crystals | Random forest on composition features, random 5-fold, `expt_gap` | MAE 0.436 eV; the same split on `steels` (312 alloys): 97.1 MPa |
| Crystals | Same forest, split by chemical system, `expt_gap` | MAE 0.465 eV (5-fold) and 0.532 eV on one held-out set, k-NN 0.630; the forest wins by a paired-bootstrap interval of [-0.153, -0.046] eV |
| Crystals | `steels` split by chemical system | only 12 systems exist; the forest's MAE rises from 97 to 129 MPa and k-NN is barely better than the mean (216 against 221 MPa) |
| Crystals | 21 cubic crystals relaxed from a 5% too-large start | MACE-MP-0 lattice constants 0.98% too large on average (18 of 21 above experiment); EMT on 7 fcc metals 0.67% mean absolute error |
| Crystals | Hull check, B2 CuAu with EMT against fcc Cu and Au | formation energy -0.002 eV/atom, so it sits on a three-phase hull by 2 meV; the real Cu-Au ground state (L1_0) is not among the prototypes, so this shows the method and the completeness caveat, not that CuAu is stable |
| Crystals | Crystal flow, 23 cubic binaries | 23 -> 23 -> 23 -> 4 survive a gap >= 3 eV gate; for the 8 held-out compounds with measured gaps the forest underestimates all 8 (MAE 4.5 eV against a 7.3 eV mean baseline, Spearman 0.83) |
| Alloys and processing | 792 equimolar alloys from 11 elements | 84 pass the fcc rule, 451 the bcc rule, 610 the size-mismatch rule alone; the Cantor alloy has VEC 8.0 and delta 1.12% |
| Alloys and processing | The 610 single-solid-solution alloys ranked on mixing entropy against size mismatch, then a batch of five | the Pareto front holds 2 alloys (CrFeMnCu, CoCrFeMnCu); the five-element alloys tie on entropy (1.609 R), and the diversity filter skips 10 near-copies to pick five different ones |
| Alloys and processing | Process maps, 49 settings each (100-400 W, 400-1600 mm/s) | conduction mode in 5 settings for 316L, 17-4PH and Ti-6Al-4V, 3 for IN718, 18 for AlSi10Mg with the table's absorptivity |
| Catalysts | CO on eight fcc(111) metals | EMT ranks Ni > Pt > Pd > Cu > Ag > Au; MACE-MP-0 gives -0.06 eV on Ni and -2.09 eV on Pd. The two rankings are uncorrelated (Spearman 0.03) |
| Catalysts | Catalyst-Agent's ORR log re-screened (227 unmodified facets, 80 oxides) | 19 materials pass the 0.9-1.1 eV *OH window, all of them in the agent's own success list; the agent's 7 other successes reach the window only after strain or doping |
| Catalysts | Catalyst-Agent's CO2RR log re-screened (46 surfaces, 13 intermetallics, unmodified and modified) | 45 of 46 PASS/FAIL verdicts agree. The exception, In3Y run 3, passes in the log without a stated formation energy; the screen fails a row with a missing descriptor by design |
| Porous and ions | MOF-5, three experimental CIFs (COD) | 424 atoms, density 0.59 g/cm3, void fraction 0.81, largest cavity 15.1 A, pore-limiting diameter 7.9 A, identical at three grid spacings |
| Porous and ions | Poisson-Boltzmann, 0.5 M in a 3 nm slit at -0.05 C/m2 | wall potential -29.39 mV against -29.35 mV from Gouy-Chapman for a single wall; Debye length 0.43 nm, so the double layers barely overlap |
| Trust | PBE and revPBE exchange against exact constraints | both recover the uniform gas and mu = 0.21951; PBE stays below the Lieb-Oxford bound (max Fx 1.776 at s = 10), revPBE crosses 1.804 at s = 3.22 |
| Trust | Single-site water model c34, published fresh-run values | density and compressibility pass (-0.2 %, -2.0 %), thermal expansion fails (-47 %); the repository claims no diffusion result, so none is graded |
| Trust | Cahn-Hilliard quench, 192 x 192 to t = 1000 | mass conserved exactly, area fraction 0.500; coarsening exponent 0.26 over the last 60 % of the run, still approaching the asymptotic 1/3 |

<p align="center"><img src="docs/img/fig_catalyst.png" alt="Histogram of 227 *OH adsorption energies from Catalyst-Agent's ORR log with the 0.9 to 1.1 eV window" width="49%"> <img src="docs/img/fig_water.png" alt="Single-site water model c34: density and compressibility within tolerance, thermal expansion 47 percent low" width="49%"></p>

</details>

## What these skills do not do

- These skills do not reproduce the papers' trained models or benchmark numbers. Each SKILL.md says which part is the paper's and which part is the script.
- Screening rules (VEC, size mismatch, keyhole number, lack-of-fusion index, hydrated-ion sieving) are necessary conditions or locating aids. None replaces an experiment or a first-principles calculation.
- No DFT or experiment was run for the results above. The adsorption energies are therefore unvalidated, and EMT and MACE-MP-0 disagree on them. The process windows come from an analytic model with table properties, so they are screening aids, not predictions of a build. Composition-only models cannot extrapolate to chemistries absent from their training data; the held-out halides in the crystal flow show this.
- `phase-stability` judges a candidate only against the phases you supply: a missing competing phase makes it look more stable than it is, and stability against decomposition is not synthesizability. `candidate-selection` is a transparent heuristic for choosing a batch, not Bayesian optimisation, and its exploration term is only as good as the calibration of the uncertainty you give it.
- Energies from different calculators are never comparable; every relaxation and adsorption output names its calculator.
- The reading list holds only papers whose titles and authors were checked against the arXiv listing. Check a paper's page before citing details from it.
- Every number a SKILL.md attributes to a paper (accuracies, counts, conductivities, descriptor windows) was checked against the paper's arXiv abstract or its public repository; GitHub links point to public repositories.
- Tutorials and unit tests say which inputs are synthetic (small examples generated with a known answer so the output can be checked) and which are published values. [`docs/tutorials/data/README.md`](docs/tutorials/data/README.md) classifies every tutorial input, and the published experiment inputs and their sources are in [`experiments/data/README.md`](experiments/data/README.md). `tests/test_provenance.py` enforces both.
- `adsorption-energy-ml` writes a simplified first-shell version of CatBERTa's text; to run CatBERTa's released checkpoints, generate text with its own code.

## For contributors

Add a skill with [CONTRIBUTING.md](CONTRIBUTING.md). Run every test with `python tests/run_all.py`. The repo layout, dependency table and test notes are in [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/dependencies.md](docs/dependencies.md).

## Citation

If you use this library, please cite:

```bibtex
@misc{baratilab2026materialsskills,
  title  = {Materials Skills: Agent Skills from the Barati Farimani Lab},
  author = {{Barati Farimani Lab}},
  year   = {2026},
  url    = {https://github.com/BaratiLab/materials-skills/tree/main}
}
```

## License

MIT
