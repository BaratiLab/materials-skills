---
title: Which skill do I need
nav_order: 3
---

# Which skill do I need?

Skills grouped by task. Each row links to the skill's page.

### Catalysis

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`catberta`](skills/catberta.html) | Adsorption-energy predictions from text descriptions of adsorbate-catalyst systems. | [hoon-ock/CatBERTa](https://github.com/hoon-ock/CatBERTa) | [link](https://doi.org/10.1021/acscatal.3c04956) |
| [`adsorb-agent`](skills/adsorb-agent.html) | The most stable adsorption configuration of an adsorbate on a surface. | [hoon-ock/CatalystAIgent](https://github.com/hoon-ock/CatalystAIgent) | [link](https://doi.org/10.1039/d5dd00298b) |
| [`catalyst-agent`](skills/catalyst-agent.html) | An agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction. | [BaratiLab/Catalyst_agent](https://github.com/BaratiLab/Catalyst_agent) | [link](https://arxiv.org/abs/2603.01311) |
| [`multi-view`](skills/multi-view.html) | The multimodal text and graph adsorption-energy model. | [hoon-ock/multi-view](https://github.com/hoon-ock/multi-view) | [link](https://arxiv.org/abs/2401.07408) |

### Crystals and molecules

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`auglichem`](skills/auglichem.html) | Augmentations for crystalline and molecular systems. | [BaratiLab/AugLiChem](https://github.com/BaratiLab/AugLiChem) | [link](https://doi.org/10.1088/2632-2153/ac9c84) |
| [`crystal-twins`](skills/crystal-twins.html) | A self-supervised pretrained CGCNN for crystal property prediction. | [RishikeshMagar/Crystal-Twins](https://github.com/RishikeshMagar/Crystal-Twins) | [link](https://doi.org/10.1038/s41524-022-00921-5) |
| [`matinformer`](skills/matinformer.html) | A pretrained language model on crystals with interpretable attention. | [hongshuh/MatInFormer](https://github.com/hongshuh/MatInFormer) | [link](https://arxiv.org/abs/2308.16259) |
| [`pretrain-roost`](skills/pretrain-roost.html) | A pretrained composition model (no structure needed). | [hongshuh/PretrainRoost](https://github.com/hongshuh/PretrainRoost) | [link](https://doi.org/10.1021/acs.jcim.3c00919) |
| [`molclr`](skills/molclr.html) | A pretrained molecular graph encoder. | [yuyangw/MolCLR](https://github.com/yuyangw/MolCLR) | [link](https://doi.org/10.1038/s42256-022-00447-x) |
| [`gpt-molberta`](skills/gpt-molberta.html) | Language-model property prediction for molecules from text descriptions. | [Suryanarayanan-Balaji/GPT-MolBERTa](https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa) | [link](https://doi.org/10.48550/arxiv.2310.03030) |

### Porous materials

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`moformer`](skills/moformer.html) | MOF property predictions from MOFid strings, without a 3D structure. | [zcao0420/MOFormer](https://github.com/zcao0420/MOFormer) | [link](https://doi.org/10.1021/jacs.2c11420) |
| [`mofgpt`](skills/mofgpt.html) | Generate MOFs with a targeted property. | [srivathsanb14/MOFGPT](https://github.com/srivathsanb14/MOFGPT) | [link](https://doi.org/10.1021/acs.jcim.5c01625) |

### Polymers

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`transpolymer`](skills/transpolymer.html) | Polymer property predictions from SMILES with a published pretrained model. | [ChangwenXu98/TransPolymer](https://github.com/ChangwenXu98/TransPolymer) | [link](https://arxiv.org/abs/2209.01307) |
| [`polymer-agent`](skills/polymer-agent.html) | An agent that optimises polymers towards property targets. | [BaratiLab/Polymer-Agent](https://github.com/BaratiLab/Polymer-Agent) | [link](https://doi.org/10.1021/acs.jcim.6c00343) |
| [`polyjarvis`](skills/polyjarvis.html) | Polymer density, Tg or bulk modulus from MD. | [arz-2/PolyJarvis](https://github.com/arz-2/PolyJarvis) | [link](https://arxiv.org/abs/2604.02537) |

### Alloys and additive manufacturing

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`alloybert`](skills/alloybert.html) | Alloy property predictions from text descriptions. | [cakshat/AlloyBERT](https://github.com/cakshat/AlloyBERT) | [link](https://doi.org/10.1016/j.commatsci.2024.113256) |
| [`meltpoolnet`](skills/meltpoolnet.html) | Melt pool predictions or the curated melt pool datasets. | [BaratiLab/MeltpoolNet](https://github.com/BaratiLab/MeltpoolNet) | [link](https://doi.org/10.1016/j.addma.2022.102817) |
| [`alloy-evaluation-agents`](skills/alloy-evaluation-agents.html) | An agent workflow for alloy evaluation (requires Thermo-Calc). | [BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation](https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation) | [link](https://doi.org/10.1016/j.addlet.2026.100355) |

### Data and literature

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`material-database-agent`](skills/material-database-agent.html) | Build a materials dataset from papers. | [BaratiLab/Material-Database-Agent](https://github.com/BaratiLab/Material-Database-Agent) | [link](https://doi.org/10.48550/arxiv.2605.04278) |
| [`matsci-llm-agents`](skills/matsci-llm-agents.html) | An LLM agent that coordinates materials databases and simulation tools. | [cakshat/MatSci-LLM-Agents](https://github.com/cakshat/MatSci-LLM-Agents) | [link](https://doi.org/10.1038/s43246-025-00994-x) |

### Simulation

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`gamd`](skills/gamd.html) | A learned graph-network force model for MD. | [BaratiLab/GAMD](https://github.com/BaratiLab/GAMD) | [link](https://arxiv.org/abs/2112.03383) |
| [`denoise-pretrain-potential`](skills/denoise-pretrain-potential.html) | A pretrained neural potential or wants to pretrain one with limited labels. | [yuyangw/Denoise-Pretrain-ML-Potential](https://github.com/yuyangw/Denoise-Pretrain-ML-Potential) | [link](https://doi.org/10.1021/acs.jctc.3c00289) |
| [`distmlip`](skills/distmlip.html) | MLIP simulation on a system too large for one GPU. | [AegisIK/DistMLIP](https://github.com/AegisIK/DistMLIP) | [link](https://arxiv.org/abs/2506.02023) |
| [`namd-agent`](skills/namd-agent.html) | An agent to set up and analyse NAMD3 biomolecular MD. | [BaratiLab/NAMD_AGENT](https://github.com/BaratiLab/NAMD_AGENT) | [link](https://doi.org/10.1039/d6dd00535g) |

### Nanoconfinement and membranes

| Skill | Use it for | Tool | Paper |
|---|---|---|---|
| [`ionnet`](skills/ionnet.html) | Predicted ion concentration profiles under nanoconfinement. | [zcao0420/IonNet](https://github.com/zcao0420/IonNet) | [link](https://arxiv.org/abs/2304.04896) |
| [`graphene-rl`](skills/graphene-rl.html) | Nanopore designs for desalination from the published agent. | [BaratiLab/Graphene-RL](https://github.com/BaratiLab/Graphene-RL) | [link](https://doi.org/10.1038/s41699-021-00246-9) |

