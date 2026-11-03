<p align="center"><img src="docs/img/banner.svg" alt="Materials Skills: 14 agent skills" width="100%"></p>

<p align="center"><a href="https://github.com/BaratiLab/materials-skills/blob/main/docs/videos.md"><img src="docs/media/preview_full.gif" width="100%" alt="Video: a morning of six tasks by voice and text, then a tour of the 14 skills"></a></p>
<p align="center"><b><a href="https://github.com/BaratiLab/materials-skills/blob/main/docs/videos.md">▶ Watch the 2-minute video</a></b>: a morning with the skills, then a tour of the library<br>
<sub>Preview runs at 4× speed. Download the <a href="docs/media/ms_full.mp4">full MP4</a>, or the two parts: the <a href="docs/media/ms_cartoon.mp4">cartoon</a> and the <a href="docs/media/ms_launch.mp4">library tour</a>.</sub></p>

<p align="center">
<a href="docs/index.md"><b>Tutorials &amp; use cases</b></a> ·
<a href="https://github.com/BaratiLab/materials-skills/blob/main/docs/videos.md">Videos</a> ·
<a href="#install">Install</a> ·
<a href="#whats-inside">Full skill list</a> ·
<a href="docs/use-cases.md">Which skill do I need?</a>
</p>

**Materials Skills**

Agent skills that take a materials project from question to shortlist, built around papers from the
[Barati Farimani Lab](https://github.com/BaratiLab) at Carnegie Mellon University. Crystals, alloys, additive-manufacturing processes, catalyst surfaces and porous materials share one spine.
Each skill is a folder with instructions the agent follows and **tested scripts that do the numbers**. The agent orchestrates, the scripts compute, and every result comes with the check that backs it.
The papers' learned models stay in the papers' own repositories; these skills are the deterministic layer around them: structure parsing and validation, process-window physics, phase-formation rules, leakage-free splits, baselines,
relaxation and adsorption with a stated calculator, and bookkeeping. The skills follow the open [Agent Skills](https://skills.sh) format, so they work with Claude Code, Claude.ai, Cursor, Codex, Gemini CLI and similar agents.

**10 of the 14 skills (🔬)** package preprints from the [Barati Farimani Lab](https://github.com/BaratiLab) at Carnegie Mellon University. Each comes with a step-by-step tutorial whose outputs were captured from the skill's own commands.

## The pipeline

```
crystal    scope -> generate -> triage -> relax -> predict -> report
alloy      scope -> generate -> triage -> predict -> process -> report
process    scope -> generate -> triage -> validate -> report
catalyst   scope -> generate -> relax -> adsorb -> validate -> report
porous     scope -> generate -> triage -> pores -> validate -> report
```

[`materials-pipeline`](skills/materials-pipeline) runs the project: it keeps one candidates table and an append-only ledger, collects each skill's JSON or CSV output into it, applies gate rules such as `vec<6.87` (a missing value fails the gate), says which skill runs next, and writes the report.

<p align="center"><img src="docs/img/fig_pipeline.png" alt="Crystal flow on 23 cubic binaries: 23 candidates through triage and relaxation, 4 after the prediction gate; predicted against experimental gaps for the 8 labelled ones" width="85%"></p>


## What's inside

🔬 marks skills that package a lab paper; their tutorial links open the step-by-step walkthrough.

### Run the project and the data

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/materials-pipeline.svg" width="80" alt=""></td><td><a href="skills/materials-pipeline"><b><code>materials-pipeline</code></b></a></td><td>Start a project, collect outputs, gate candidates, advance stages, write the report</td><td>Orchestrates the skills below</td></tr>
<tr><td><img src="docs/icons/materials-literature-rag.svg" width="80" alt=""></td><td><a href="skills/materials-literature-rag"><b><code>materials-literature-rag</code></b></a> 🔬</td><td>Page-cited answers from your own PDF library, plus the lab&#x27;s materials reading list (33 papers)</td><td><a href="https://arxiv.org/abs/2406.00031">AMGPT</a> · <a href="https://arxiv.org/abs/2605.04278">Material Database Agent</a> · <a href="docs/tutorials/materials-literature-rag.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/materials-data.svg" width="80" alt=""></td><td><a href="skills/materials-data"><b><code>materials-data</code></b></a></td><td>Matbench tasks, table summary, duplicate-label audit, element and value filters</td><td>Matbench benchmark (Dunn et al. 2020)</td></tr>
<tr><td><img src="docs/icons/materials-eval.svg" width="80" alt=""></td><td><a href="skills/materials-eval"><b><code>materials-eval</code></b></a></td><td>Metrics against the mean baseline, paired bootstrap, generator validity, uniqueness and novelty, CIF folders</td><td>Benchmark and generator metrics</td></tr>
</table>

### Structures and material classes

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/crystal-structure-tools.svg" width="80" alt=""></td><td><a href="skills/crystal-structure-tools"><b><code>crystal-structure-tools</code></b></a> 🔬</td><td>Parse CIFs with symmetry, validate distances, charge and density, build prototypes, space group</td><td><a href="https://arxiv.org/abs/2602.11123">Materials Knowledge Navigation Agent</a> · <a href="docs/tutorials/crystal-structure-tools.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/alloy-design.svg" width="80" alt=""></td><td><a href="skills/alloy-design"><b><code>alloy-design</code></b></a> 🔬</td><td>VEC, size mismatch, mixing entropy, melting point; Guo and Zhang-Yang phase rules; palette enumeration</td><td><a href="https://arxiv.org/abs/2403.19783">AlloyBERT</a> · <a href="docs/tutorials/alloy-design.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/mof-design.svg" width="80" alt=""></td><td><a href="skills/mof-design"><b><code>mof-design</code></b></a> 🔬</td><td>Density, void fraction, largest cavity and pore-limiting diameter from a CIF</td><td><a href="https://arxiv.org/abs/2506.00198">MOFGPT</a> · <a href="https://arxiv.org/abs/2210.14188">MOFormer</a> · <a href="docs/tutorials/mof-design.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/polymer-design.svg" width="80" alt=""></td><td><a href="skills/polymer-design"><b><code>polymer-design</code></b></a> 🔬</td><td>Validate repeat units, descriptors, capped oligomers</td><td><a href="https://arxiv.org/abs/2601.16376">Polymer-Agent</a> · <a href="docs/tutorials/polymer-design.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/membrane-nanopore.svg" width="80" alt=""></td><td><a href="skills/membrane-nanopore"><b><code>membrane-nanopore</code></b></a> 🔬</td><td>Carve graphene pores, effective diameter, hydrated-ion sieving, MD flux and rejection</td><td><a href="https://arxiv.org/abs/2101.07399">RL for graphene nanopores</a> · <a href="docs/tutorials/membrane-nanopore.md">tutorial</a></td></tr>
</table>

### Simulation

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/simulation-input-lint.svg" width="80" alt=""></td><td><a href="skills/simulation-input-lint"><b><code>simulation-input-lint</code></b></a></td><td>Lint INCAR, KPOINTS, POSCAR and LAMMPS inputs; first converged value of a convergence series</td><td>LLM agents for DFT and MD inputs</td></tr>
<tr><td><img src="docs/icons/mlip-relaxation.svg" width="80" alt=""></td><td><a href="skills/mlip-relaxation"><b><code>mlip-relaxation</code></b></a> 🔬</td><td>Relax and fit equations of state with EMT or MACE-MP-0, always naming the calculator</td><td><a href="https://arxiv.org/abs/2506.02023">DistMLIP</a> · <a href="docs/tutorials/mlip-relaxation.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/catalyst-adsorption.svg" width="80" alt=""></td><td><a href="skills/catalyst-adsorption"><b><code>catalyst-adsorption</code></b></a> 🔬</td><td>Build slabs, enumerate top, bridge and hollow sites, relax and rank adsorption energies</td><td><a href="https://arxiv.org/abs/2410.16658">Adsorb-Agent</a> · <a href="https://arxiv.org/abs/2603.01311">Catalyst-Agent</a> · <a href="docs/tutorials/catalyst-adsorption.md">tutorial</a></td></tr>
</table>

### Prediction and processing

<table>
<tr><th width="96"></th><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Paper · Tutorial</th></tr>
<tr><td><img src="docs/icons/crystal-property-ml.svg" width="80" alt=""></td><td><a href="skills/crystal-property-ml"><b><code>crystal-property-ml</code></b></a> 🔬</td><td>Magpie-style features, chemical-system splits, leakage report, baselines (mean, k-NN, ridge, forest)</td><td><a href="https://arxiv.org/abs/2308.16259">MatInformer</a> · <a href="https://arxiv.org/abs/2205.01893">Crystal Twins</a> · <a href="docs/tutorials/crystal-property-ml.md">tutorial</a></td></tr>
<tr><td><img src="docs/icons/additive-manufacturing.svg" width="80" alt=""></td><td><a href="skills/additive-manufacturing"><b><code>additive-manufacturing</code></b></a> 🔬</td><td>Rosenthal melt pool, keyhole and lack-of-fusion flags, power-speed windows, G-code lint</td><td><a href="https://arxiv.org/abs/2510.02567">Agentic AM alloy evaluation</a> · <a href="https://arxiv.org/abs/2201.11662">MeltpoolNet</a> · <a href="docs/tutorials/additive-manufacturing.md">tutorial</a></td></tr>
</table>

## Install

```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && python tests/run_all.py
npx skills add ./ --all                  # every skill, into your agent
npx skills add ./ --skill crystal-structure-tools        # one skill
npx skills add ./ --list                 # see what's inside without installing
```

## Installing groups of skills

Install a whole group by naming its skills, for example "Structures and material classes":
```bash
npx skills add ./ --skill crystal-structure-tools --skill alloy-design --skill mof-design --skill polymer-design --skill membrane-nanopore
```

Run any skill's tests with `python skills/<skill>/tests/*.py`.

## Real results

Everything below was produced by the skills' own commands; `experiments/*.sh` chains them and the outputs are in `docs/results/`.

| Check | Result |
|---|---|
| Matbench `expt_gap` (4604 compounds), mean-baseline MAE | 1.143 eV, matching the published dummy baseline (1.144) |
| Random forest on composition features, random 5-fold, `expt_gap` | MAE 0.436 eV; the same split on `steels` (312 alloys): 97.1 MPa |
| Same forest, split by chemical system, `expt_gap` | MAE 0.465 eV (5-fold) and 0.532 eV on one held-out set, k-NN 0.630; the forest wins by a paired-bootstrap interval of [-0.153, -0.046] eV |
| `steels` split by chemical system | only 12 systems exist; the forest's MAE rises from 97 to 129 MPa and k-NN is barely better than the mean (216 against 221 MPa) |
| 21 cubic crystals relaxed from a 5% too-large start | MACE-MP-0 lattice constants 0.98% too large on average (18 of 21 above experiment); EMT on 7 fcc metals 0.67% mean absolute error |
| MOF-5, three experimental CIFs (COD) | 424 atoms, density 0.59 g/cm3, void fraction 0.81, largest cavity 15.1 A, pore-limiting diameter 7.9 A, identical at three grid spacings |
| 792 equimolar alloys from 11 elements | 84 pass the fcc rule, 451 the bcc rule, 610 the size-mismatch rule alone; the Cantor alloy has VEC 8.0 and delta 1.12% |
| Process maps, 49 settings each (100-400 W, 400-1600 mm/s) | conduction mode in 5 settings for 316L, 17-4PH and Ti-6Al-4V, 3 for IN718, 18 for AlSi10Mg with the table's absorptivity |
| CO on eight fcc(111) metals | EMT ranks Ni > Pt > Pd > Cu > Ag > Au; MACE-MP-0 gives -0.06 eV on Ni and -2.09 eV on Pd. The two rankings are uncorrelated (Spearman 0.03) |
| Crystal flow, 23 cubic binaries | 23 -> 23 -> 23 -> 4 survive a gap >= 3 eV gate; for the 8 held-out compounds with measured gaps the forest underestimates all 8 (MAE 4.5 eV against a 7.3 eV mean baseline, Spearman 0.83) |

Limits, stated plainly: no DFT or experiment was run here, so the adsorption energies are not validated and the two calculators disagree; the process windows use an analytic model with table properties and are screening aids, not predictions of a build; the alloy rules are
necessary conditions, not a phase diagram; the composition-only models cannot extrapolate to chemistries that are absent from their training data (the held-out halides show it); and unit-test fixtures are small synthetic examples by design.
Re-run with [`experiments/README.md`](experiments/README.md).

## Dependencies

| Needs | Skills |
|---|---|
| nothing (standard library) | `materials-pipeline`, `alloy-design`, `additive-manufacturing`, `simulation-input-lint`, `materials-data` (formula parsing only) |
| `numpy` | `crystal-structure-tools`, `crystal-property-ml`, `materials-eval`, `membrane-nanopore` |
| `numpy`, `scipy` | `mof-design` |
| `ase` (+ `mace-torch` for the machine-learned potential) | `mlip-relaxation`, `catalyst-adsorption` |
| `scikit-learn` | random forest and gradient boosting in `crystal-property-ml` (optional) |
| `rdkit` | `polymer-design` |
| `matminer` | `materials-data fetch` (optional) |
| `spglib` | `crystal-structure-tools symmetry` (optional) |
| `pypdf`, `rank_bm25`; optional `sentence-transformers` | `materials-literature-rag` |

Tests that need a missing package print `SKIP` and exit 0, so the stdlib skills can be checked anywhere. The media tools (`tools/make_figures.py`, `make_icons.py`, `make_video.py`, `make_cartoon.py`, `join_videos.py`) additionally need `matplotlib`, `pillow`, `numpy`, `imageio`, `imageio-ffmpeg` and `resvg-py` (or `cairosvg`). The soundtrack is synthesized, so no text-to-speech tool is needed.
`tools/make_elements.py` regenerates the element table in `references/` from pymatgen; the shipped copies need nothing.

## Tests

```bash
python tests/run_all.py                      # every skill's tests, the end-to-end flow test and the CLI smoke test (exit 1 on failure)
python skills/<skill>/tests/test_*.py        # one skill
```

## Scope and honesty notes

- These skills do not reproduce the papers' trained models or benchmark numbers. Each SKILL.md says which part is the paper's and which part is the script.
- Screening rules (VEC, size mismatch, keyhole number, lack-of-fusion index, hydrated-ion sieving) are necessary conditions or locating aids. None replaces an experiment or a first-principles calculation.
- Energies from different calculators are never comparable; every relaxation and adsorption output names its calculator.
- The reading list holds only papers whose titles and authors were checked against the arXiv listing. Check a paper's page before citing details from it.

## Repo layout

```
skills/<skill-name>/
├── SKILL.md          # frontmatter (name, description) + instructions
├── scripts/          # deterministic code the agent runs
├── tests/            # runnable checks (fixtures are synthetic unless a file under tests/data says otherwise)
└── references/       # tables and data loaded on demand (some skills)
_template/            # starter skill (ignored by the installer)
tests/                # run_all.py, test_flow.py (end-to-end), smoke_cli.py
tools/                # make_figures.py, make_icons.py, make_video.py, make_cartoon.py, join_videos.py regenerate all media
experiments/          # shell scripts that run the real experiments with the skills' commands
docs/                 # website: use cases, tutorials, videos, icons, figures, recorded results, media (GitHub Pages)
```

## Contributing a new skill

See [CONTRIBUTING.md](CONTRIBUTING.md).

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
