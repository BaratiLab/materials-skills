<p align="center"><img src="img/banner.svg" alt="Materials Skills" width="100%"></p>

<video src="media/ms_full.mp4" poster="media/poster_full.jpg" controls playsinline preload="metadata" width="100%"></video>

**Watch:** a morning with the skills, then a tour of all 14 ([video page](videos.md))

# Materials Skills — Barati Farimani Lab, Carnegie Mellon University

Agent skills for materials discovery: crystals, alloys, additive-manufacturing processes, catalyst surfaces and porous materials. Each skill packages instructions and tested scripts. The agent orchestrates and the tools compute. They work with Claude Code, Claude.ai, Cursor, Codex, Gemini CLI and other agents that follow the open Agent Skills format.

```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --all
```

🔬 marks skills that package a lab paper; their tutorial links open the step-by-step walkthrough.

### Run the project and the data

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/materials-pipeline.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-pipeline"><b><code>materials-pipeline</code></b></a></td><td>Start a project, collect outputs, gate candidates, advance stages, write the report</td><td>Orchestrates the skills below</td></tr>
<tr><td><img src="icons/materials-literature-rag.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-literature-rag"><b><code>materials-literature-rag</code></b></a> 🔬</td><td>Page-cited answers from your own PDF library, plus the lab&#x27;s materials reading list (33 papers)</td><td><a href="https://arxiv.org/abs/2406.00031">AMGPT</a> · <a href="https://arxiv.org/abs/2605.04278">Material Database Agent</a> · <a href="tutorials/materials-literature-rag.md">tutorial</a></td></tr>
<tr><td><img src="icons/materials-data.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-data"><b><code>materials-data</code></b></a></td><td>Matbench tasks, table summary, duplicate-label audit, element and value filters</td><td>Matbench benchmark (Dunn et al. 2020)</td></tr>
<tr><td><img src="icons/materials-eval.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-eval"><b><code>materials-eval</code></b></a></td><td>Metrics against the mean baseline, paired bootstrap, generator validity, uniqueness and novelty, CIF folders</td><td>Benchmark and generator metrics</td></tr>
</table>

### Structures and material classes

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/crystal-structure-tools.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-structure-tools"><b><code>crystal-structure-tools</code></b></a> 🔬</td><td>Parse CIFs with symmetry, validate distances, charge and density, build prototypes, space group</td><td><a href="https://arxiv.org/abs/2602.11123">Materials Knowledge Navigation Agent</a> · <a href="tutorials/crystal-structure-tools.md">tutorial</a></td></tr>
<tr><td><img src="icons/alloy-design.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/alloy-design"><b><code>alloy-design</code></b></a> 🔬</td><td>VEC, size mismatch, mixing entropy, melting point; Guo and Zhang-Yang phase rules; palette enumeration</td><td><a href="https://arxiv.org/abs/2403.19783">AlloyBERT</a> · <a href="tutorials/alloy-design.md">tutorial</a></td></tr>
<tr><td><img src="icons/mof-design.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/mof-design"><b><code>mof-design</code></b></a> 🔬</td><td>Density, void fraction, largest cavity and pore-limiting diameter from a CIF</td><td><a href="https://arxiv.org/abs/2506.00198">MOFGPT</a> · <a href="https://arxiv.org/abs/2210.14188">MOFormer</a> · <a href="tutorials/mof-design.md">tutorial</a></td></tr>
<tr><td><img src="icons/polymer-design.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-design"><b><code>polymer-design</code></b></a> 🔬</td><td>Validate repeat units, descriptors, capped oligomers</td><td><a href="https://arxiv.org/abs/2601.16376">Polymer-Agent</a> · <a href="tutorials/polymer-design.md">tutorial</a></td></tr>
<tr><td><img src="icons/membrane-nanopore.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/membrane-nanopore"><b><code>membrane-nanopore</code></b></a> 🔬</td><td>Carve graphene pores, effective diameter, hydrated-ion sieving, MD flux and rejection</td><td><a href="https://arxiv.org/abs/2101.07399">RL for graphene nanopores</a> · <a href="tutorials/membrane-nanopore.md">tutorial</a></td></tr>
</table>

### Simulation

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/simulation-input-lint.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/simulation-input-lint"><b><code>simulation-input-lint</code></b></a></td><td>Lint INCAR, KPOINTS, POSCAR and LAMMPS inputs; first converged value of a convergence series</td><td>LLM agents for DFT and MD inputs</td></tr>
<tr><td><img src="icons/mlip-relaxation.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/mlip-relaxation"><b><code>mlip-relaxation</code></b></a> 🔬</td><td>Relax and fit equations of state with EMT or MACE-MP-0, always naming the calculator</td><td><a href="https://arxiv.org/abs/2506.02023">DistMLIP</a> · <a href="tutorials/mlip-relaxation.md">tutorial</a></td></tr>
<tr><td><img src="icons/catalyst-adsorption.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/catalyst-adsorption"><b><code>catalyst-adsorption</code></b></a> 🔬</td><td>Build slabs, enumerate top, bridge and hollow sites, relax and rank adsorption energies</td><td><a href="https://arxiv.org/abs/2410.16658">Adsorb-Agent</a> · <a href="https://arxiv.org/abs/2603.01311">Catalyst-Agent</a> · <a href="tutorials/catalyst-adsorption.md">tutorial</a></td></tr>
</table>

### Prediction and processing

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="icons/crystal-property-ml.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-property-ml"><b><code>crystal-property-ml</code></b></a> 🔬</td><td>Magpie-style features, chemical-system splits, leakage report, baselines (mean, k-NN, ridge, forest)</td><td><a href="https://arxiv.org/abs/2308.16259">MatInformer</a> · <a href="https://arxiv.org/abs/2205.01893">Crystal Twins</a> · <a href="tutorials/crystal-property-ml.md">tutorial</a></td></tr>
<tr><td><img src="icons/additive-manufacturing.svg" width="80" alt=""></td><td><a href="https://github.com/BaratiLab/materials-skills/tree/main/skills/additive-manufacturing"><b><code>additive-manufacturing</code></b></a> 🔬</td><td>Rosenthal melt pool, keyhole and lack-of-fusion flags, power-speed windows, G-code lint</td><td><a href="https://arxiv.org/abs/2510.02567">Agentic AM alloy evaluation</a> · <a href="https://arxiv.org/abs/2201.11662">MeltpoolNet</a> · <a href="tutorials/additive-manufacturing.md">tutorial</a></td></tr>
</table>

## Research skills (from lab papers)
[Use cases and pipelines](use-cases.md)

- [AMGPT and the Material Database Agent (page-cited answers from your papers)](tutorials/materials-literature-rag.md)
- [Materials Knowledge Navigation Agent (structures an agent can trust)](tutorials/crystal-structure-tools.md)
- [AlloyBERT (descriptors and phase rules for alloy palettes)](tutorials/alloy-design.md)
- [MOFGPT and MOFormer (geometric descriptors for frameworks)](tutorials/mof-design.md)
- [Polymer-Agent (repeat units an agent can trust)](tutorials/polymer-design.md)
- [Deep reinforcement learning for graphene nanopores (geometry and sieving)](tutorials/membrane-nanopore.md)
- [DistMLIP (relaxation with a named calculator)](tutorials/mlip-relaxation.md)
- [Adsorb-Agent and Catalyst-Agent (adsorption sites and energies)](tutorials/catalyst-adsorption.md)
- [MatInformer and Crystal Twins (leakage-free baselines for crystal properties)](tutorials/crystal-property-ml.md)
- [Agentic AM alloy evaluation and MeltpoolNet (process windows from power and speed)](tutorials/additive-manufacturing.md)

## Core skills
`materials-pipeline`, `materials-data`, `materials-eval`, `simulation-input-lint`. See the [repository README](https://github.com/BaratiLab/materials-skills/blob/main/README.md) for what each does.

## Writing your own skill
See [CONTRIBUTING.md](https://github.com/BaratiLab/materials-skills/blob/main/CONTRIBUTING.md).
