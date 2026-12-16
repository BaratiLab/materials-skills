---
name: materials-skills-guide
description: "Chooses among the 25 BaratiLab SciML Materials Skills, which wrap the Barati Farimani Lab's published materials tools (catalysis, crystals and molecules, MOFs, polymers, alloys, simulation, nanoconfinement, literature mining), and chains them for multi-tool tasks. Use first when the user describes a materials modeling task and it is not clear which tool applies. It runs nothing itself."
---

# materials-skills-guide

A routing guide for the 25 skills in this collection. Each tool skill downloads and runs one published tool; this guide only helps pick between them.

## How to choose

- Choose by the output the user wants and the input they have (structure, composition, SMILES, text, MOFid), not by a single keyword.
- If two skills fit, name both, say how they differ, and ask one question before loading either.
- Load only the skills you need. For a multi-step task, use the workflows below and run one skill at a time.
- If no skill fits, say so. Do not stretch a skill to cover an unrelated task, and do not answer from memory as if a tool had run.

## Which skill

### Adsorption energy and catalysis

- Predict adsorption energy from a text description of an OC20-style adsorbate-catalyst entry: `catberta`
- Predict it with the multimodal text-and-graph model: `multi-view`
- Find the most stable adsorption configuration on a surface: `adsorb-agent`
- Retrieve bulk structures, cut facets and evaluate adsorption energies for a reaction through MCP servers: `catalyst-agent`

### Pretrained encoders and augmentation

- Crystals, from structure, with few labels: `crystal-twins`
- Compositions only, no structure: `pretrain-roost`
- Crystals as a language model on space-group information: `matinformer`
- Molecules as graphs: `molclr`
- Molecules from text descriptions: `gpt-molberta`
- Augmentations for crystals or molecules: `auglichem`

### MOFs

- Predict a MOF property from a MOFid string: `moformer`
- Generate MOFs toward a property target: `mofgpt`

### Polymers

- Predict a property from SMILES: `transpolymer`
- Optimize polymers toward property targets: `polymer-agent`
- Density, Tg or bulk modulus from MD: `polyjarvis`

### Alloys and additive manufacturing

- Alloy property from a text description: `alloybert`
- Melt pool predictions or datasets: `meltpoolnet`
- Agent workflow with Thermo-Calc: `alloy-evaluation-agents`

### Simulation

- Learned graph-network force model for MD: `gamd`
- Pretrained neural potential, or pretraining one with limited labels: `denoise-pretrain-potential`
- MLIP simulation too large for one GPU: `distmlip`
- NAMD3 biomolecular MD through an agent: `namd-agent`

### Data, literature and agents

- Build a dataset from papers: `material-database-agent`
- An LLM agent that coordinates Materials Project, CrystaLLM and ASE: `matsci-llm-agents`

### Nanoconfinement

- Ion concentration profiles under nanoconfinement: `ionnet`

## Workflows

Tools do not pipe into each other. The agent carries results from one to the next and checks the format first.

- Design a MOF for a target property: `mofgpt` then `moformer`. Both tools work from MOFid strings. The agent checks the column layout of mofgpt's generation CSVs against the dataset layout MOFormer's config expects before pointing one at the other.
- From polymer property prediction to simulation: `transpolymer` then `polymer-agent` then `polyjarvis`. The carried item is a repeat-unit SMILES with `*` at the chain ends, the form PolyJarvis takes (for example `*CC(*)c1ccccc1`). The agent converts the candidate to that form if needed.
- Find and score adsorption configurations on a catalyst: `catalyst-agent` then `adsorb-agent` then `catberta` then `multi-view`. The carried items are the surface (a CIF file) and the adsorbate. catberta and multi-view take OC20-style entries, so the agent describes the system in that form before using them.
- From papers to alloy evaluation: `material-database-agent` then `alloybert` then `meltpoolnet` then `alloy-evaluation-agents`. Tables travel between the tools as CSV files. The agent maps the extracted columns to the inputs each model's config expects.
- Train on few labels with self-supervised pretraining: `auglichem` then `crystal-twins` then `molclr`. Choose by data type: crystal-twins for crystals, molclr for molecules. AugLiChem is a library, so the agent imports its augmentations into the fine-tuning code rather than running a pipeline.

## Before running anything

- Check the skill's Platform section against this machine first. If it does not fit, say so before downloading anything.
- Each skill's `scripts/setup.sh` needs network access and writes to `~/.cache/materials-skills` (or `$MATERIALS_SKILLS_HOME`). Ask the user to approve both if the sandbox blocks them.
- Downloads of model weights can be hundreds of megabytes. Datasets (`--with-data`) can be several gigabytes; add that flag only when the user needs the data.
- Many tools need a GPU, a license (Thermo-Calc), NAMD3 or an API key. Check the skill's Also needed section and tell the user what is missing instead of working around it.
- Use the skill's Smallest run section to check an installation, and report it as a check, not as results.

## Registering an MCP server

Four skills (`catalyst-agent`, `namd-agent`, `polymer-agent`, `alloy-evaluation-agents`) expose MCP servers. The tool READMEs give the server command; registering it depends on the client. The forms below are general MCP conventions, not taken from those READMEs, so check the client's documentation if they fail.

- Claude Code: `claude mcp add <name> -- <command> <args>`
- Codex: a `[mcp_servers.<name>]` table with `command` and `args` in `~/.codex/config.toml`
- Clients that read a JSON file: an `mcpServers` entry with `command`, `args` and optionally `env`

Use absolute paths. `namd-agent`'s README gives a complete JSON entry, and `alloy-evaluation-agents` documents `uv run main.py <client>` to install its servers into a supported client. Follow those over the general forms.
