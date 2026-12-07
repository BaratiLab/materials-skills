---
title: "Home"
permalink: /
nav_order: 1
---

<p align="center"><img src="img/banner.svg" alt="Materials Skills" width="100%"></p>

<video src="media/ms_full.mp4" poster="media/poster_full.jpg" controls playsinline preload="metadata" width="100%"></video>

Agent skills that give an AI agent the working habits of a materials scientist: ask for a crystal, an alloy, a catalyst or a polymer and it runs the real calculations, checks the results and keeps a record of why each candidate was kept or dropped. Each skill is a folder with instructions the agent follows and **tested scripts that do the numbers**. They follow the open [Agent Skills](https://skills.sh) format and work with Claude Code, Claude.ai, Cursor, Codex and Gemini CLI.

```bash
npx skills add BaratiLab/materials-skills --all
```

Then ask in plain language, for example *"Which equimolar alloys from Co, Cr, Fe, Mn, Ni and Cu should form a single fcc phase?"* Only some skills? `--skill alloy-design --skill catalyst-screening`. Extra Python packages are listed on the [dependencies](dependencies.md) page.

## Where to start

- **Your own files?** [Use your own data](use-your-own-data.md): which columns you can name, which are fixed, and how results enter a project.
- **A question, not a skill name?** [Which skill do I need?](use-cases.md) maps questions to skills, flows stage by stage and the check each skill fills.
- **How far to trust the numbers?** [Results and limits](results-and-limits.md) lists what the skills produced on real inputs and what that does not show.

## Tutorials

Every skill has a step-by-step tutorial that runs its commands on real inputs and shows the output.

### Discover: run the project and the data

- [`materials-pipeline`](tutorials/materials-pipeline.md)
- [`materials-literature-rag`](tutorials/materials-literature-rag.md)
- [`materials-data`](tutorials/materials-data.md)
- [`materials-eval`](tutorials/materials-eval.md)
- [`candidate-selection`](tutorials/candidate-selection.md)

### Discover: crystals, alloys and processing

- [`crystal-structure-tools`](tutorials/crystal-structure-tools.md)
- [`alloy-design`](tutorials/alloy-design.md)
- [`mlip-relaxation`](tutorials/mlip-relaxation.md)
- [`crystal-property-ml`](tutorials/crystal-property-ml.md)
- [`crystal-augmentation`](tutorials/crystal-augmentation.md)
- [`crystal-text`](tutorials/crystal-text.md)
- [`additive-manufacturing`](tutorials/additive-manufacturing.md)
- [`phase-stability`](tutorials/phase-stability.md)

### Discover: catalysts

- [`catalyst-adsorption`](tutorials/catalyst-adsorption.md)
- [`adsorption-energy-ml`](tutorials/adsorption-energy-ml.md)
- [`catalyst-screening`](tutorials/catalyst-screening.md)

### Discover: porous materials, membranes and ions

- [`mof-design`](tutorials/mof-design.md)
- [`membrane-nanopore`](tutorials/membrane-nanopore.md)
- [`ion-nanoconfinement`](tutorials/ion-nanoconfinement.md)

### Discover: polymers and CO2 solvents

- [`polymer-design`](tutorials/polymer-design.md)
- [`polymer-property-ml`](tutorials/polymer-property-ml.md)
- [`polymer-md`](tutorials/polymer-md.md)
- [`ionic-liquid-co2`](tutorials/ionic-liquid-co2.md)

### Trust: checking the simulator

- [`simulation-input-lint`](tutorials/simulation-input-lint.md)
- [`xc-functional-check`](tutorials/xc-functional-check.md)
- [`mlff-md-stability`](tutorials/mlff-md-stability.md)
- [`water-model-validation`](tutorials/water-model-validation.md)
- [`thermal-transport-md`](tutorials/thermal-transport-md.md)
- [`phase-field`](tutorials/phase-field.md)
