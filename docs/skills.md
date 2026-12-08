---
title: Skills
nav_order: 2
---

# Skills

Each link opens the skill page on GitHub.

### Catalysis

| Skill | Tool | What it does |
|---|---|---|
| [`catberta`](https://github.com/BaratiLab/materials-skills/blob/main/skills/catberta/SKILL.md) | [hoon-ock/CatBERTa](https://github.com/hoon-ock/CatBERTa) | Predict adsorption energy from a text description of the adsorbate-catalyst system with a RoBERTa encoder, without a relaxation. |
| [`adsorb-agent`](https://github.com/BaratiLab/materials-skills/blob/main/skills/adsorb-agent/SKILL.md) | [hoon-ock/CatalystAIgent](https://github.com/hoon-ock/CatalystAIgent) | An LLM agent that proposes and ranks adsorption configurations on catalytic surfaces; the repository also includes the algorithmic baseline `ocp-demo`. |
| [`catalyst-agent`](https://github.com/BaratiLab/materials-skills/blob/main/skills/catalyst-agent/SKILL.md) | [BaratiLab/Catalyst_agent](https://github.com/BaratiLab/Catalyst_agent) | LLM agent for catalyst screening, exposed as five MCP stdio servers: CIF resources, structure retrieval, structure modification, energy evaluation and Perplexity deep research. |

### Crystals and molecules

| Skill | Tool | What it does |
|---|---|---|
| [`auglichem`](https://github.com/BaratiLab/materials-skills/blob/main/skills/auglichem/SKILL.md) | [BaratiLab/AugLiChem](https://github.com/BaratiLab/AugLiChem) | Data augmentation library for crystals and molecules, for graph-based property models. |
| [`crystal-twins`](https://github.com/BaratiLab/materials-skills/blob/main/skills/crystal-twins/SKILL.md) | [RishikeshMagar/Crystal-Twins](https://github.com/RishikeshMagar/Crystal-Twins) | Self-supervised learning framework for crystals based on the Barlow Twins loss and a SimSiamese network, with a pretrained CGCNN tested on Matbench and Materials Project data. |
| [`matinformer`](https://github.com/BaratiLab/materials-skills/blob/main/skills/matinformer/SKILL.md) | [hongshuh/MatInFormer](https://github.com/hongshuh/MatInFormer) | Transformer language model for interpretable materials property prediction that tokenises crystal structure information including space-group symmetry. |

### Porous materials

| Skill | Tool | What it does |
|---|---|---|
| [`moformer`](https://github.com/BaratiLab/materials-skills/blob/main/skills/moformer/SKILL.md) | [zcao0420/MOFormer](https://github.com/zcao0420/MOFormer) | Self-supervised transformer for metal-organic framework property prediction from MOFid strings. |
| [`mofgpt`](https://github.com/BaratiLab/materials-skills/blob/main/skills/mofgpt/SKILL.md) | [srivathsanb14/MOFGPT](https://github.com/srivathsanb14/MOFGPT) | Pipeline that fine-tunes a generative model on MOF data, generates candidates, trains a reinforcement-learning stage towards a property target, and analyses the outputs against the training data. |

### Polymers

| Skill | Tool | What it does |
|---|---|---|
| [`transpolymer`](https://github.com/BaratiLab/materials-skills/blob/main/skills/transpolymer/SKILL.md) | [ChangwenXu98/TransPolymer](https://github.com/ChangwenXu98/TransPolymer) | RoBERTa-style transformer pretrained on polymer SMILES, fine-tuned for polymer property prediction. |
| [`polymer-agent`](https://github.com/BaratiLab/materials-skills/blob/main/skills/polymer-agent/SKILL.md) | [BaratiLab/Polymer-Agent](https://github.com/BaratiLab/Polymer-Agent) | MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints. |
| [`polyjarvis`](https://github.com/BaratiLab/materials-skills/blob/main/skills/polyjarvis/SKILL.md) | [arz-2/PolyJarvis](https://github.com/arz-2/PolyJarvis) | All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. |

### Alloys and additive manufacturing

| Skill | Tool | What it does |
|---|---|---|
| [`alloybert`](https://github.com/BaratiLab/materials-skills/blob/main/skills/alloybert/SKILL.md) | [cakshat/AlloyBERT](https://github.com/cakshat/AlloyBERT) | Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. |
| [`alloylang`](https://github.com/BaratiLab/materials-skills/blob/main/skills/alloylang/SKILL.md) | [BaratiLab/AlloyLang](https://github.com/BaratiLab/AlloyLang) | A typed alloy language, evidence-linked patent extraction, a mixed symbolic and numerical tokenizer and a PyTorch encoder with masked-language pretraining objectives. |
| [`meltpoolnet`](https://github.com/BaratiLab/materials-skills/blob/main/skills/meltpoolnet/SKILL.md) | [BaratiLab/MeltpoolNet](https://github.com/BaratiLab/MeltpoolNet) | Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning. |
| [`agentam`](https://github.com/BaratiLab/materials-skills/blob/main/skills/agentam/SKILL.md) | [BaratiLab/AgentAM](https://github.com/BaratiLab/AgentAM) | MCP server giving an LLM agent access to CFD-trained polynomial surrogates of spatter and melt pool geometry for SS316L laser powder bed fusion; assigns a defect regime and searches for low-spatter parameters. |
| [`alloy-evaluation-agents`](https://github.com/BaratiLab/materials-skills/blob/main/skills/alloy-evaluation-agents/SKILL.md) | [BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) | Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`). |
| [`openlpbf`](https://github.com/BaratiLab/materials-skills/blob/main/skills/openlpbf/SKILL.md) | [BaratiLab/openlpbf](https://github.com/BaratiLab/openlpbf) | Open-source simulation of laser powder bed fusion from part file to build record: pre-processing, part-scale thermal history and distortion, melt-pool fast tiers with a process map, and powder spreading. |

### Data and literature

| Skill | Tool | What it does |
|---|---|---|
| [`material-database-agent`](https://github.com/BaratiLab/materials-skills/blob/main/skills/material-database-agent/SKILL.md) | [BaratiLab/Material-Database-Agent](https://github.com/BaratiLab/Material-Database-Agent) | Extracts materials measurements from research articles and figures: a PDF conversion server (Marker MCP), extraction prototypes and benchmark studies on MeltpoolNet, refractory HEA/CCA and P3HT OFET data. |

### Simulation

| Skill | Tool | What it does |
|---|---|---|
| [`dft-functional-search`](https://github.com/BaratiLab/materials-skills/blob/main/skills/dft-functional-search/SKILL.md) | [BaratiLab/DFT_functional_agentic_searcher](https://github.com/BaratiLab/DFT_functional_agentic_searcher) | Reproduction package for agent-guided discovery of DFT exchange-correlation functionals: MGCDB84 fixed-density screening, frozen-functional evaluation on MGCDB84 and GSCDB, and the prompts, MCP servers and coordinator workflow for a new agent search. |
| [`gamd`](https://github.com/BaratiLab/materials-skills/blob/main/skills/gamd/SKILL.md) | [BaratiLab/GAMD](https://github.com/BaratiLab/GAMD) | Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training. |
| [`denoise-pretrain-potential`](https://github.com/BaratiLab/materials-skills/blob/main/skills/denoise-pretrain-potential/SKILL.md) | [yuyangw/Denoise-Pretrain-ML-Potential](https://github.com/yuyangw/Denoise-Pretrain-ML-Potential) | Denoise pretraining of invariant and equivariant GNN potentials on non-equilibrium molecules, then fine-tuning for potential prediction (ANI-1, ANI-1x, ISO17, MD22, SPICE). |
| [`distmlip`](https://github.com/BaratiLab/materials-skills/blob/main/skills/distmlip/SKILL.md) | [AegisIK/DistMLIP](https://github.com/AegisIK/DistMLIP) | Library for graph-parallel multi-GPU inference with machine-learned interatomic potentials: CHGNet and TensorNet (MatGL), MACE and UMA (fairchem). |
| [`smiles-forcefield`](https://github.com/BaratiLab/materials-skills/blob/main/skills/smiles-forcefield/SKILL.md) | [BaratiLab/smiles-forcefield](https://github.com/BaratiLab/smiles-forcefield) | Backend and website that take SMILES and generate GROMACS, LAMMPS and NAMD-compatible force-field packages using OpenFF Sage 2.2.1 with AmberTools AM1-BCC charges. |

### Water and nanofluidics

| Skill | Tool | What it does |
|---|---|---|
| [`single-site-water-agents`](https://github.com/BaratiLab/materials-skills/blob/main/skills/single-site-water-agents/SKILL.md) | [BaratiLab/Single-Site-Water-AI-Agents](https://github.com/BaratiLab/Single-Site-Water-AI-Agents) | Research companion for an agent-discovered single-bead water model: frozen candidate c34, parameters, property comparison, LAMMPS plugin and example input, and the campaign source and audit. |
| [`water-symbolic-swarm`](https://github.com/BaratiLab/materials-skills/blob/main/skills/water-symbolic-swarm/SKILL.md) | [BaratiLab/Water-Symbolic-Swarm](https://github.com/BaratiLab/Water-Symbolic-Swarm) | A neutral, local three-site water potential with analytic short-range, angular, orientational and embedding interactions, with a LAMMPS plugin example and the evidence behind the reported numbers. |
| [`ionnet`](https://github.com/BaratiLab/materials-skills/blob/main/skills/ionnet/SKILL.md) | [zcao0420/IonNet](https://github.com/zcao0420/IonNet) | Neural network that predicts ion concentration profiles in nanochannels from channel width, molarity and ion type. |
| [`graphene-rl`](https://github.com/BaratiLab/materials-skills/blob/main/skills/graphene-rl/SKILL.md) | [zcao0420/Graphene-RL](https://github.com/zcao0420/Graphene-RL) | CNN surrogate and deep reinforcement learning agent that design graphene nanopores for water desalination. |

