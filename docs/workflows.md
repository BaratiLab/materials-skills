---
title: Workflows
nav_order: 3
---

# Workflows

Some tasks need more than one tool. These are sample workflows that can be run with the skills in this collection. You describe the task in plain language; you do not need to name a tool or a model, and the agent picks the skills. The steps use each tool as its skill page describes, which gives the setup and follows the authors' README for the rest. The tools do not pipe into each other: the agent carries results from one to the next, and each workflow says what is carried and what it checks first.

## Design a MOF for a target property

Generate metal-organic framework candidates toward a property target and compare them with a predictor.

1. [`mofgpt`](skills/mofgpt.html): Fine-tune the published MOFGPT model on a MOF dataset, generate candidates, train the reinforcement-learning stage toward a target such as CH4 adsorption, and compare the generated MOFs with the training data. Writes generations as CSV files.
2. [`moformer`](skills/moformer.html): Train or fine-tune a structure-agnostic MOF property predictor that works from the MOFid string, to score or rank candidates.

**Hand-off.** Both tools work from MOFid strings. The mofgpt skill writes the generated MOFs as MOFid strings, and the moformer skill predicts the property for them.

Sample request:

> Generate new MOF candidates with high methane adsorption, then rank them with a property predictor.

## From polymer property prediction to simulation

Predict and optimize polymer properties, then check the best candidate with molecular dynamics.

1. [`transpolymer`](skills/transpolymer.html): Predict polymer properties from SMILES with the published pretrained model.
2. [`polymer-agent`](skills/polymer-agent.html): Run single- or multi-property constrained optimization with latent-space decoding and chemistry-aware constraints, through two MCP servers: one for property prediction and one for generation. It depends on two companion polymer libraries (TransPolymer and Open-Macromolecule variants) installed in editable mode, and the generation server's paths have to be pointed at your copy.
3. [`polyjarvis`](skills/polyjarvis.html): Run all-atom MD of the amorphous polymer from a repeat-unit SMILES and report density, glass transition temperature and bulk modulus. Needs EMC and LAMMPS on a GPU workstation for real runs; its tests and plan replay run without them.

**Hand-off.** The carried item is a repeat-unit SMILES with `*` at the chain ends, the form PolyJarvis takes (for example `*CC(*)c1ccccc1`). The agent converts the candidate to that form if needed.

Sample request:

> Find a polymer with a higher glass transition temperature, then simulate the best candidate to confirm its density and Tg.

## Find and score adsorption configurations on a catalyst

Go from a reaction to adsorption energies, with a fast text-based model as a cross-check.

1. [`catalyst-agent`](skills/catalyst-agent.html): Retrieve bulk structures, cut facets and evaluate adsorption energies through its MCP servers, installed with Python 3.11.
2. [`adsorb-agent`](skills/adsorb-agent.html): Identify the most stable adsorption configuration on the surface, then post-process the results to filter anomalies. The skill has an install script and a readiness check for Linux with an NVIDIA GPU.
3. [`catberta`](skills/catberta.html): Predict adsorption energy from a text description of the adsorbate-catalyst system (Open Catalyst Project style).
4. [`multi-view`](skills/multi-view.html): Alternatively, use the multimodal text-and-graph model for text-only adsorption-energy regression.

**Hand-off.** The carried items are the surface (a CIF file) and the adsorbate. catberta and multi-view take OC20-style entries, so the agent describes the system in that form before using them.

Sample request:

> Evaluate CO adsorption on copper facets, then find the most stable adsorption site.

## From papers to alloy evaluation

Build a dataset from the literature, train property models, and evaluate alloys for additive manufacturing.

1. [`material-database-agent`](skills/material-database-agent.html): Extract measurements from research articles and figures; its published studies cover melt-pool data and refractory alloy mechanical properties.
2. [`alloybert`](skills/alloybert.html): Train a transformer on text inputs to predict properties such as elastic modulus and yield strength.
3. [`meltpoolnet`](skills/meltpoolnet.html): Use its regression and classification datasets and models for melt-pool geometry, modes and defects, in a Python 3.7 environment.
4. [`alloy-evaluation-agents`](skills/alloy-evaluation-agents.html): Evaluate candidate alloys with the additive-manufacturing, Thermo-Calc and workspace MCP servers. Needs a Thermo-Calc license.

**Hand-off.** Tables travel between the tools as CSV files. The agent maps the extracted columns to the inputs each model's config expects.

Sample request:

> Extract yield-strength data from these papers, train a model on it, then evaluate the top alloys with Thermo-Calc.

## Train on few labels with self-supervised pretraining

Start from a pretrained encoder and fine-tune it on a small labeled set, with augmentations from a shared library.

1. [`auglichem`](skills/auglichem.html): Supply augmentations for crystalline and molecular systems, plus the authors' benchmark datasets.
2. [`crystal-twins`](skills/crystal-twins.html): For crystals: Barlow Twins and SimSiamese pretraining with a pretrained CGCNN, then fine-tuning.
3. [`molclr`](skills/molclr.html): For molecules: contrastive pretraining of a graph encoder on unlabeled molecules, then fine-tuning on property data.

**Hand-off.** Choose by data type: crystal-twins for crystals, molclr for molecules. AugLiChem is a library, so the agent imports its augmentations into the fine-tuning code rather than running a pipeline.

Sample request:

> I have 200 labeled crystals. Fine-tune a pretrained self-supervised encoder on them.

