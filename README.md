<p align="center"><img src="docs/img/banner.svg" alt="Materials Skills: 26 agent skills that point to the lab's published tools" width="100%"></p>

<p align="center">
<a href="https://baratilab.github.io/materials-skills/"><b>Docs</b></a> ·
<a href="#install">Install</a> ·
<a href="#whats-inside">Full skill list</a> ·
<a href="docs/use-cases.md">Which skill do I need?</a>
</p>

**Materials Skills** gives an AI agent the lab's own materials tools. Each of the 26 skills is a
`SKILL.md` that names a tool published by the [Barati Farimani Lab](https://github.com/BaratiLab) at Carnegie Mellon
University (or a collaborator), with its repository, paper and the install and run steps from that repository's README.

- predicting adsorption energy from text;
- screening catalysts with an agent;
- pretraining a crystal, MOF, polymer or alloy model;
- running polymer MD end to end;
- generating MOFs with reinforcement learning.

The repository contains no scripts of its own. The published tools do the work, and the agent is told to run them as
published rather than write substitutes. The skills work with Claude Code, Claude.ai, Cursor, Codex, Gemini CLI and any
agent that reads the open [Agent Skills](https://skills.sh) format.

### How it works

| ① Install | ② Ask | ③ Run the published tool |
|---|---|---|
| `npx skills add BaratiLab/materials-skills --all` | *"Predict the adsorption energy of CO on this slab with CatBERTa"* | The agent reads the skill, follows the tool's own setup and run steps, and reports the tool's output with the paper it comes from |

## What's inside

26 skills, each pointing to a tool published by the lab or a collaborator. Not sure which one you need? See **[docs/use-cases.md](docs/use-cases.md)**.

### Catalysis

<table>
<tr><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Tool &middot; Paper</th></tr>
<tr><td><a href="skills/catberta"><b><code>catberta</code></b></a></td><td>A fast adsorption-energy estimate, or the text embedding, for OC20-style adsorbate and slab entries.</td><td><a href="https://github.com/hoon-ock/CatBERTa">hoon-ock/CatBERTa</a> &middot; <a href="https://doi.org/10.1021/acscatal.3c04956">paper</a></td></tr>
<tr><td><a href="skills/adsorb-agent"><b><code>adsorb-agent</code></b></a></td><td>The most stable adsorption configuration of an adsorbate on a surface.</td><td><a href="https://github.com/hoon-ock/CatalystAIgent">hoon-ock/CatalystAIgent</a> &middot; <a href="https://github.com/hoon-ock/CatalystAIgent">paper</a></td></tr>
<tr><td><a href="skills/catalyst-agent"><b><code>catalyst-agent</code></b></a></td><td>An agent to retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction.</td><td><a href="https://github.com/BaratiLab/Catalyst_agent">BaratiLab/Catalyst_agent</a> &middot; <a href="https://arxiv.org/abs/2603.01311">paper</a></td></tr>
<tr><td><a href="skills/multi-view"><b><code>multi-view</code></b></a></td><td>The multimodal text and graph adsorption-energy model.</td><td><a href="https://github.com/hoon-ock/multi-view">hoon-ock/multi-view</a> &middot; <a href="https://arxiv.org/abs/2401.07408">paper</a></td></tr>
</table>

### Crystals and molecules

<table>
<tr><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Tool &middot; Paper</th></tr>
<tr><td><a href="skills/auglichem"><b><code>auglichem</code></b></a></td><td>Augmentations for crystal and molecule property models, from the published library.</td><td><a href="https://github.com/BaratiLab/AugLiChem">BaratiLab/AugLiChem</a> &middot; <a href="https://doi.org/10.1088/2632-2153/ac9c84">paper</a></td></tr>
<tr><td><a href="skills/crystal-twins"><b><code>crystal-twins</code></b></a></td><td>A pretrained crystal graph encoder when you have few labelled crystals.</td><td><a href="https://github.com/RishikeshMagar/Crystal-Twins">RishikeshMagar/Crystal-Twins</a> &middot; <a href="https://github.com/RishikeshMagar/Crystal-Twins">paper</a></td></tr>
<tr><td><a href="skills/matinformer"><b><code>matinformer</code></b></a></td><td>A pretrained language model on crystals with interpretable attention.</td><td><a href="https://github.com/hongshuh/MatInFormer">hongshuh/MatInFormer</a> &middot; <a href="https://arxiv.org/abs/2308.16259">paper</a></td></tr>
<tr><td><a href="skills/pretrain-roost"><b><code>pretrain-roost</code></b></a></td><td>A pretrained composition model (no structure needed).</td><td><a href="https://github.com/hongshuh/PretrainRoost">hongshuh/PretrainRoost</a> &middot; <a href="https://doi.org/10.1021/acs.jcim.3c00919">paper</a></td></tr>
<tr><td><a href="skills/molclr"><b><code>molclr</code></b></a></td><td>A pretrained molecular graph encoder.</td><td><a href="https://github.com/yuyangw/MolCLR">yuyangw/MolCLR</a> &middot; <a href="https://doi.org/10.1038/s42256-022-00447-x">paper</a></td></tr>
<tr><td><a href="skills/gpt-molberta"><b><code>gpt-molberta</code></b></a></td><td>Language-model property prediction for molecules from text descriptions.</td><td><a href="https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa">Suryanarayanan-Balaji/GPT-MolBERTa</a> &middot; <a href="https://github.com/Suryanarayanan-Balaji/GPT-MolBERTa">paper</a></td></tr>
</table>

### Porous materials

<table>
<tr><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Tool &middot; Paper</th></tr>
<tr><td><a href="skills/moformer"><b><code>moformer</code></b></a></td><td>MOF property predictions from structures or MOFid strings.</td><td><a href="https://github.com/zcao0420/MOFormer">zcao0420/MOFormer</a> &middot; <a href="https://doi.org/10.1021/jacs.2c11420">paper</a></td></tr>
<tr><td><a href="skills/mofgpt"><b><code>mofgpt</code></b></a></td><td>To generate MOFs with a targeted property.</td><td><a href="https://github.com/srivathsanb14/MOFGPT">srivathsanb14/MOFGPT</a> &middot; <a href="https://github.com/srivathsanb14/MOFGPT">paper</a></td></tr>
</table>

### Polymers

<table>
<tr><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Tool &middot; Paper</th></tr>
<tr><td><a href="skills/transpolymer"><b><code>transpolymer</code></b></a></td><td>Polymer property predictions from SMILES with a published pretrained model.</td><td><a href="https://github.com/ChangwenXu98/TransPolymer">ChangwenXu98/TransPolymer</a> &middot; <a href="https://arxiv.org/abs/2209.01307">paper</a></td></tr>
<tr><td><a href="skills/polymer-agent"><b><code>polymer-agent</code></b></a></td><td>An agent that optimises polymers towards property targets.</td><td><a href="https://github.com/BaratiLab/Polymer-Agent">BaratiLab/Polymer-Agent</a> &middot; <a href="https://github.com/BaratiLab/Polymer-Agent">paper</a></td></tr>
<tr><td><a href="skills/polyjarvis"><b><code>polyjarvis</code></b></a></td><td>Polymer density, Tg or bulk modulus from MD.</td><td><a href="https://github.com/arz-2/PolyJarvis">arz-2/PolyJarvis</a> &middot; <a href="https://arxiv.org/abs/2604.02537">paper</a></td></tr>
</table>

### Alloys and additive manufacturing

<table>
<tr><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Tool &middot; Paper</th></tr>
<tr><td><a href="skills/alloybert"><b><code>alloybert</code></b></a></td><td>Alloy property predictions from text descriptions.</td><td><a href="https://github.com/cakshat/AlloyBERT">cakshat/AlloyBERT</a> &middot; <a href="https://github.com/cakshat/AlloyBERT">paper</a></td></tr>
<tr><td><a href="skills/meltpoolnet"><b><code>meltpoolnet</code></b></a></td><td>Melt pool predictions or the curated melt pool datasets.</td><td><a href="https://github.com/BaratiLab/MeltpoolNet">BaratiLab/MeltpoolNet</a> &middot; <a href="https://doi.org/10.1016/j.addma.2022.102817">paper</a></td></tr>
<tr><td><a href="skills/alloy-evaluation-agents"><b><code>alloy-evaluation-agents</code></b></a></td><td>An agent workflow for alloy evaluation, if you have Thermo-Calc.</td><td><a href="https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation">BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation</a> &middot; <a href="https://github.com/BaratiLab/Agentic-Additive-Manufacturing-Alloy-Evaluation">paper</a></td></tr>
</table>

### Data and literature

<table>
<tr><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Tool &middot; Paper</th></tr>
<tr><td><a href="skills/material-database-agent"><b><code>material-database-agent</code></b></a></td><td>To build a materials dataset from papers.</td><td><a href="https://github.com/BaratiLab/Material-Database-Agent">BaratiLab/Material-Database-Agent</a> &middot; <a href="https://github.com/BaratiLab/Material-Database-Agent">paper</a></td></tr>
<tr><td><a href="skills/matsci-llm-agents"><b><code>matsci-llm-agents</code></b></a></td><td>An LLM agent that coordinates materials databases and simulation tools.</td><td><a href="https://github.com/cakshat/MatSci-LLM-Agents">cakshat/MatSci-LLM-Agents</a> &middot; <a href="https://github.com/cakshat/MatSci-LLM-Agents">paper</a></td></tr>
</table>

### Simulation

<table>
<tr><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Tool &middot; Paper</th></tr>
<tr><td><a href="skills/gamd"><b><code>gamd</code></b></a></td><td>A learned graph-network force model for MD.</td><td><a href="https://github.com/BaratiLab/GAMD">BaratiLab/GAMD</a> &middot; <a href="https://arxiv.org/abs/2112.03383">paper</a></td></tr>
<tr><td><a href="skills/denoise-pretrain-potential"><b><code>denoise-pretrain-potential</code></b></a></td><td>A pretrained neural potential or wants to pretrain one with limited labels.</td><td><a href="https://github.com/yuyangw/Denoise-Pretrain-ML-Potential">yuyangw/Denoise-Pretrain-ML-Potential</a> &middot; <a href="https://doi.org/10.1021/acs.jctc.3c00289">paper</a></td></tr>
<tr><td><a href="skills/distmlip"><b><code>distmlip</code></b></a></td><td>MLIP simulation on a system too large for one GPU.</td><td><a href="https://github.com/AegisIK/DistMLIP">AegisIK/DistMLIP</a> &middot; <a href="https://arxiv.org/abs/2506.02023">paper</a></td></tr>
<tr><td><a href="skills/namd-agent"><b><code>namd-agent</code></b></a></td><td>An agent to set up and analyse NAMD3 biomolecular MD.</td><td><a href="https://github.com/BaratiLab/NAMD_AGENT">BaratiLab/NAMD_AGENT</a> &middot; <a href="https://github.com/BaratiLab/NAMD_AGENT">paper</a></td></tr>
</table>

### Nanoconfinement and membranes

<table>
<tr><th align="left">Skill</th><th align="left">What you can ask for</th><th align="left">Tool &middot; Paper</th></tr>
<tr><td><a href="skills/ionnet"><b><code>ionnet</code></b></a></td><td>Ion concentration profiles under nanoconfinement without running MD.</td><td><a href="https://github.com/zcao0420/IonNet">zcao0420/IonNet</a> &middot; <a href="https://arxiv.org/abs/2304.04896">paper</a></td></tr>
<tr><td><a href="skills/graphene-rl"><b><code>graphene-rl</code></b></a></td><td>Nanopore designs for desalination from the published agent.</td><td><a href="https://github.com/zcao0420/Graphene-RL">zcao0420/Graphene-RL</a> &middot; <a href="https://github.com/zcao0420/Graphene-RL">paper</a></td></tr>
</table>

## Read this before relying on a skill

- Install and run steps are copied from each tool's README. Check the README if a command fails, since repositories change.
- Lab papers without a public repository (for example Text to Band Gap and the ionic-liquid CO2 model) have no skill here, and neither do repositories with no published paper.
- `pretrain-roost` links a paper matched by authors and topic; its README does not cite one.

## Install

```bash
# Install every skill in this repo
npx skills add BaratiLab/materials-skills --all

# Pick skills interactively
npx skills add BaratiLab/materials-skills

# Install one skill
npx skills add BaratiLab/materials-skills --skill transpolymer

# Install globally for Claude Code only
npx skills add BaratiLab/materials-skills --all -g -a claude-code

# See what's inside without installing
npx skills add BaratiLab/materials-skills --list
```

## Installing groups of skills

Install a whole group by naming its skills, for example polymers:

```bash
npx skills add BaratiLab/materials-skills --skill transpolymer --skill polymer-agent --skill polyjarvis
```

## Dependencies

Installing a skill needs nothing but the installer. Each skill's own setup section lists what its tool needs, copied from the tool's README. Things to expect:

- Most tools pin older Python, PyTorch or CUDA versions and ship their own conda or uv environment. Use that environment, not your default one.
- Several need a GPU, and some checkpoints are only available on request (the skill says which).
- `alloy-evaluation-agents` needs a Thermo-Calc licence. `matsci-llm-agents` needs `OPENAI_API` and `MP_API` keys. `catalyst-agent` includes a Perplexity research server.
- The skills were written from the READMEs; the tools themselves were not run when the pages were written.

## Repo layout

```
skills/<skill-name>/
└── SKILL.md          # frontmatter (name, description) + source, setup, run, caveats
_template/            # starter skill (ignored by the installer)
docs/                 # website: skill list and use cases (GitHub Pages)
```

## Contributing a new skill

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Citing

Cite the paper of each tool you use; the skill page links it. This repository only points to them.

## License

MIT, for the skill pages in this repository. Each tool keeps its own licence; see its repository.
