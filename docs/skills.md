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
| [`multi-view`](https://github.com/BaratiLab/materials-skills/blob/main/skills/multi-view/SKILL.md) | [hoon-ock/multi-view](https://github.com/hoon-ock/multi-view) | Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts. |

### Crystals and molecules

| Skill | Tool | What it does |
|---|---|---|
| [`auglichem`](https://github.com/BaratiLab/materials-skills/blob/main/skills/auglichem/SKILL.md) | [BaratiLab/AugLiChem](https://github.com/BaratiLab/AugLiChem) | Data augmentation library for crystals and molecules, for graph-based property models. |
| [`crystal-twins`](https://github.com/BaratiLab/materials-skills/blob/main/skills/crystal-twins/SKILL.md) | [RishikeshMagar/Crystal-Twins](https://github.com/RishikeshMagar/Crystal-Twins) | Self-supervised learning framework for crystals based on the Barlow Twins loss and a SimSiamese network, with a pretrained CGCNN tested on Matbench and Materials Project data. |
| [`matinformer`](https://github.com/BaratiLab/materials-skills/blob/main/skills/matinformer/SKILL.md) | [hongshuh/MatInFormer](https://github.com/hongshuh/MatInFormer) | Transformer language model for interpretable materials property prediction that tokenises crystal structure information including space-group symmetry. |
| [`pretrain-roost`](https://github.com/BaratiLab/materials-skills/blob/main/skills/pretrain-roost/SKILL.md) | [hongshuh/PretrainRoost](https://github.com/hongshuh/PretrainRoost) | Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs. |
| [`molclr`](https://github.com/BaratiLab/materials-skills/blob/main/skills/molclr/SKILL.md) | [yuyangw/MolCLR](https://github.com/yuyangw/MolCLR) | Molecular contrastive learning of representations with graph neural networks: pretraining on unlabelled molecules and fine-tuning on property data. |
| [`gpt-molberta`](https://github.com/BaratiLab/materials-skills/blob/main/skills/gpt-molberta/SKILL.md) | [Suryanarayanan-Balaji/GPT-MolBERTa](https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa) | Text-based molecular property prediction: molecules are described in text (atom types, elemental properties) instead of SMILES, and BERT and RoBERTa models are compared on MoleculeNet regression tasks. |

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
| [`meltpoolnet`](https://github.com/BaratiLab/materials-skills/blob/main/skills/meltpoolnet/SKILL.md) | [BaratiLab/MeltpoolNet](https://github.com/BaratiLab/MeltpoolNet) | Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning. |
| [`alloy-evaluation-agents`](https://github.com/BaratiLab/materials-skills/blob/main/skills/alloy-evaluation-agents/SKILL.md) | [BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) | Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`). |

### Data and literature

| Skill | Tool | What it does |
|---|---|---|
| [`material-database-agent`](https://github.com/BaratiLab/materials-skills/blob/main/skills/material-database-agent/SKILL.md) | [BaratiLab/Material-Database-Agent](https://github.com/BaratiLab/Material-Database-Agent) | Extracts materials measurements from research articles and figures: a PDF conversion server (Marker MCP), extraction prototypes and benchmark studies on MeltpoolNet, refractory HEA/CCA and P3HT OFET data. |
| [`matsci-llm-agents`](https://github.com/BaratiLab/materials-skills/blob/main/skills/matsci-llm-agents/SKILL.md) | [cakshat/MatSci-LLM-Agents](https://github.com/cakshat/MatSci-LLM-Agents) | Multi-agent LLM framework that retrieves data from the Materials Project and MatWeb, runs continuum simulations (cellular automata, Monte Carlo Potts), generates crystal structures with CrystaLLM and runs ASE molecular dynamics. |

### Simulation

| Skill | Tool | What it does |
|---|---|---|
| [`gamd`](https://github.com/BaratiLab/materials-skills/blob/main/skills/gamd/SKILL.md) | [BaratiLab/GAMD](https://github.com/BaratiLab/GAMD) | Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training. |
| [`denoise-pretrain-potential`](https://github.com/BaratiLab/materials-skills/blob/main/skills/denoise-pretrain-potential/SKILL.md) | [yuyangw/Denoise-Pretrain-ML-Potential](https://github.com/yuyangw/Denoise-Pretrain-ML-Potential) | Denoise pretraining of invariant and equivariant GNN potentials on non-equilibrium molecules, then fine-tuning for potential prediction (ANI-1, ANI-1x, ISO17, MD22, SPICE). |
| [`distmlip`](https://github.com/BaratiLab/materials-skills/blob/main/skills/distmlip/SKILL.md) | [AegisIK/DistMLIP](https://github.com/AegisIK/DistMLIP) | Library for graph-parallel multi-GPU inference with machine-learned interatomic potentials: CHGNet and TensorNet (MatGL), MACE and UMA (fairchem). |
| [`namd-agent`](https://github.com/BaratiLab/materials-skills/blob/main/skills/namd-agent/SKILL.md) | [BaratiLab/NAMD_AGENT](https://github.com/BaratiLab/NAMD_AGENT) | MCP server for building, running and analysing molecular-dynamics workflows with HTMD/MoleculeKit and NAMD3: protein in water, protein-ligand, protein-protein, protein-nucleic-acid and protein-membrane systems, plus trajectory analysis, QA and PyMOL/ffmpeg visualisation. |

### Nanoconfinement and membranes

| Skill | Tool | What it does |
|---|---|---|
| [`ionnet`](https://github.com/BaratiLab/materials-skills/blob/main/skills/ionnet/SKILL.md) | [zcao0420/IonNet](https://github.com/zcao0420/IonNet) | Neural network that predicts ion concentration profiles in nanochannels from channel width, molarity and ion type. |
| [`graphene-rl`](https://github.com/BaratiLab/materials-skills/blob/main/skills/graphene-rl/SKILL.md) | [zcao0420/Graphene-RL](https://github.com/zcao0420/Graphene-RL) | CNN surrogate and deep reinforcement learning agent that design graphene nanopores for water desalination. |

