---
title: Use cases
nav_order: 3
---

# Use cases: which skill do I need?

All 26 skills point to a tool from the lab or a collaborator. Pick by what you want to do.

### Catalysis

| Skill | Paper | Best for |
|---|---|---|
| [`catberta`](https://github.com/BaratiLab/materials-skills/tree/main/skills/catberta) | [Ock, Guntuboina, Barati Farimani, ACS Catal. 13, 16032 (2023)](https://doi.org/10.1021/acscatal.3c04956) | Predict adsorption energy from a text description of the adsorbate-catalyst system with a RoBERTa encoder, without a relaxation. |
| [`adsorb-agent`](https://github.com/BaratiLab/materials-skills/tree/main/skills/adsorb-agent) | [Adsorb-Agent: autonomous identification of stable adsorption configurations via an LLM agent](https://github.com/hoon-ock/CatalystAIgent) | An LLM agent that proposes and ranks adsorption configurations on catalytic surfaces; the repository also includes the algorithmic baseline `ocp-demo`. |
| [`catalyst-agent`](https://github.com/BaratiLab/materials-skills/tree/main/skills/catalyst-agent) | [Chandrasekhar, Ock, Barati Farimani, arXiv:2603.01311](https://arxiv.org/abs/2603.01311) | LLM agent for catalyst screening, exposed as five MCP stdio servers: CIF resources, structure retrieval, structure modification, energy evaluation and Perplexity deep research. Reaction files for CO2RR, NRR and ORR are included. |
| [`multi-view`](https://github.com/BaratiLab/materials-skills/tree/main/skills/multi-view) | [Ock, Badrinarayanan, Magar, Antony, Barati Farimani, arXiv:2401.07408](https://arxiv.org/abs/2401.07408) | Multimodal self-supervised pretraining that aligns a text description of the adsorbate-catalyst system (CatBERTa) with a graph embedding (Equiformer), then text-only regression for adsorption energy, plus prediction and analysis scripts. |

### Crystals and molecules

| Skill | Paper | Best for |
|---|---|---|
| [`auglichem`](https://github.com/BaratiLab/materials-skills/tree/main/skills/auglichem) | [Magar et al., Mach. Learn.: Sci. Technol. 3, 045015 (2022)](https://doi.org/10.1088/2632-2153/ac9c84) | Data augmentation library for crystals and molecules, for graph-based property models. |
| [`crystal-twins`](https://github.com/BaratiLab/materials-skills/tree/main/skills/crystal-twins) | [Magar, Wang, Barati Farimani, Crystal Twins: self-supervised learning for crystalline material property prediction](https://github.com/RishikeshMagar/Crystal-Twins) | Self-supervised learning framework for crystals based on the Barlow Twins loss and a SimSiamese network, with a pretrained CGCNN tested on Matbench and Materials Project data. |
| [`matinformer`](https://github.com/BaratiLab/materials-skills/tree/main/skills/matinformer) | [Huang, Magar, Xu, Barati Farimani, arXiv:2308.16259](https://arxiv.org/abs/2308.16259) | Transformer language model for interpretable materials property prediction that tokenises crystal structure information including space-group symmetry. |
| [`pretrain-roost`](https://github.com/BaratiLab/materials-skills/tree/main/skills/pretrain-roost) | [Huang, Magar, Barati Farimani, Pretraining strategies for structure agnostic material property prediction, J. Chem. Inf. Model. (2024)](https://doi.org/10.1021/acs.jcim.3c00919) | Self-supervised pretraining for the composition-based Roost model, with Matbench 5-fold data and example runs. |
| [`molclr`](https://github.com/BaratiLab/materials-skills/tree/main/skills/molclr) | [Wang, Wang, Cao, Barati Farimani, Nat. Mach. Intell. (2022)](https://doi.org/10.1038/s42256-022-00447-x) | Molecular contrastive learning of representations with graph neural networks: pretraining on unlabelled molecules and fine-tuning on property data. |
| [`gpt-molberta`](https://github.com/BaratiLab/materials-skills/tree/main/skills/gpt-molberta) | [GPT-MolBERTa: GPT molecular features language model for molecular property prediction](https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa) | Text-based molecular property prediction: molecules are described in text (atom types, elemental properties) instead of SMILES, and BERT and RoBERTa models are compared on MoleculeNet regression tasks. |

### Porous materials

| Skill | Paper | Best for |
|---|---|---|
| [`moformer`](https://github.com/BaratiLab/materials-skills/tree/main/skills/moformer) | [Cao, Magar, Wang, Barati Farimani, JACS 145, 2958 (2023)](https://doi.org/10.1021/jacs.2c11420) | Self-supervised transformer for metal-organic framework property prediction from MOFid strings. |
| [`mofgpt`](https://github.com/BaratiLab/materials-skills/tree/main/skills/mofgpt) | [MOFGPT: metal-organic framework generation with reinforcement learning](https://github.com/srivathsanb14/MOFGPT) | Pipeline that fine-tunes a generative model on MOF data, generates candidates, trains a reinforcement-learning stage towards a property target, and analyses the outputs against the training data. |

### Polymers

| Skill | Paper | Best for |
|---|---|---|
| [`transpolymer`](https://github.com/BaratiLab/materials-skills/tree/main/skills/transpolymer) | [Xu, Wang, Barati Farimani, npj Comput. Mater. 9, 64 (2023)](https://arxiv.org/abs/2209.01307) | RoBERTa-style transformer pretrained on polymer SMILES, fine-tuned for polymer property prediction. |
| [`polymer-agent`](https://github.com/BaratiLab/materials-skills/tree/main/skills/polymer-agent) | [Polymer-Agent: LLM agent for polymer discovery](https://github.com/BaratiLab/Polymer-Agent) | MCP server for polymer inverse design and property optimisation: single-property and multi-property constrained optimisation, latent-space decoding and chemistry-aware constraints. |
| [`polyjarvis`](https://github.com/BaratiLab/materials-skills/tree/main/skills/polyjarvis) | [Zhao, Chandrasekhar, Barati Farimani, arXiv:2604.02537](https://arxiv.org/abs/2604.02537) | All-atom MD of amorphous polymers end to end: repeat-unit SMILES to an EMC-built cell, LAMMPS equilibration, then density, glass transition temperature and bulk modulus. Code owns every simulation file and gate; a language model makes a few bounded decisions, and the pipeline also runs with no model. |

### Alloys and additive manufacturing

| Skill | Paper | Best for |
|---|---|---|
| [`alloybert`](https://github.com/BaratiLab/materials-skills/tree/main/skills/alloybert) | [AlloyBERT: alloy property prediction with large language models](https://github.com/cakshat/AlloyBERT) | Transformer encoder that predicts alloy properties, such as elastic modulus and yield strength, from textual inputs. The repository includes the MPEA (Young's modulus) and RAYS (refractory yield strength) datasets. |
| [`meltpoolnet`](https://github.com/BaratiLab/materials-skills/tree/main/skills/meltpoolnet) | [Akbari et al., Additive Manufacturing 55, 102817 (2022)](https://doi.org/10.1016/j.addma.2022.102817) | Datasets and code for melt pool geometry, mode and defect prediction in metal additive manufacturing with machine learning. |
| [`alloy-evaluation-agents`](https://github.com/BaratiLab/materials-skills/tree/main/skills/alloy-evaluation-agents) | [Multi-agent MCP workflow for additive manufacturing alloy evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) | Multi-agent workflow configuration for alloy evaluation for additive manufacturing through MCP servers (`additive-manufacturing`, `thermo-calc`, `workspace-agent`). |

### Data and literature

| Skill | Paper | Best for |
|---|---|---|
| [`material-database-agent`](https://github.com/BaratiLab/materials-skills/tree/main/skills/material-database-agent) | [Material Database Agent](https://github.com/BaratiLab/Material-Database-Agent) | Extracts materials measurements from research articles and figures: a PDF conversion server (Marker MCP), extraction prototypes and benchmark studies on MeltpoolNet, refractory HEA/CCA and P3HT OFET data. |
| [`matsci-llm-agents`](https://github.com/BaratiLab/materials-skills/tree/main/skills/matsci-llm-agents) | [Modular large language model agents for multi-task computational materials science](https://github.com/cakshat/MatSci-LLM-Agents) | Multi-agent LLM framework that retrieves data from the Materials Project and MatWeb, runs continuum simulations (cellular automata, Monte Carlo Potts), generates crystal structures with CrystaLLM and runs ASE molecular dynamics. |

### Simulation

| Skill | Paper | Best for |
|---|---|---|
| [`gamd`](https://github.com/BaratiLab/materials-skills/tree/main/skills/gamd) | [Li, Meidani, Yadav, Barati Farimani, arXiv:2112.03383](https://arxiv.org/abs/2112.03383) | Graph neural network accelerated molecular dynamics: data generation from classical MD (Lennard-Jones, TIP3P, TIP4P-Ew) and DFT water data, and training. |
| [`denoise-pretrain-potential`](https://github.com/BaratiLab/materials-skills/tree/main/skills/denoise-pretrain-potential) | [Wang, Xu, Li, Barati Farimani, J. Chem. Theory Comput. (2023)](https://doi.org/10.1021/acs.jctc.3c00289) | Denoise pretraining of invariant and equivariant GNN potentials on non-equilibrium molecules, then fine-tuning for potential prediction (ANI-1, ANI-1x, ISO17, MD22, SPICE). |
| [`distmlip`](https://github.com/BaratiLab/materials-skills/tree/main/skills/distmlip) | [Han, Deng, Barati Farimani, Ceder, arXiv:2506.02023](https://arxiv.org/abs/2506.02023) | Library for graph-parallel multi-GPU inference with machine-learned interatomic potentials: CHGNet and TensorNet (MatGL), MACE and UMA (fairchem). It wraps the original model packages, so their features carry over. |
| [`namd-agent`](https://github.com/BaratiLab/materials-skills/tree/main/skills/namd-agent) | [Automating MD simulations for proteins using large language models: NAMD-agent](https://github.com/BaratiLab/NAMD_AGENT) | MCP server for building, running and analysing molecular-dynamics workflows with HTMD/MoleculeKit and NAMD3: protein in water, protein-ligand, protein-protein, protein-nucleic-acid and protein-membrane systems, plus trajectory analysis, QA and PyMOL/ffmpeg visualisation. |

### Nanoconfinement and membranes

| Skill | Paper | Best for |
|---|---|---|
| [`ionnet`](https://github.com/BaratiLab/materials-skills/tree/main/skills/ionnet) | [Cao, Wang, Lorsung, Barati Farimani, arXiv:2304.04896](https://arxiv.org/abs/2304.04896) | Neural network that predicts ion concentration profiles in nanochannels from channel width, molarity and ion type. |
| [`graphene-rl`](https://github.com/BaratiLab/materials-skills/tree/main/skills/graphene-rl) | [Efficient water desalination with graphene nanopores obtained using artificial intelligence](https://github.com/zcao0420/Graphene-RL) | CNN surrogate and deep reinforcement learning agent that design graphene nanopores for water desalination. |
