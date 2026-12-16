---
name: matsci-llm-agents
description: "Multi-agent LLM framework that retrieves data from the Materials Project and MatWeb, runs continuum simulations (cellular automata, Monte Carlo Potts), generates crystal structures with CrystaLLM and runs ASE molecular dynamics. Use when the user wants an LLM agent that coordinates materials databases and simulation tools. Wraps the published tool at https://github.com/cakshat/MatSci-LLM-Agents."
metadata:
  group: "Data and literature"
  order: 20
  tagline: "LLM agent coordinating materials databases and simulation tools"
  venue: "Commun. Mater. 2026"
---

# matsci-llm-agents

Multi-agent LLM framework that retrieves data from the Materials Project and MatWeb, runs continuum simulations (cellular automata, Monte Carlo Potts), generates crystal structures with CrystaLLM and runs ASE molecular dynamics.

## Source

- Code: <https://github.com/cakshat/MatSci-LLM-Agents>
- License: MIT
- Pinned commit: `cb43dcc234cd69f26d4aabaffc118c9ed09fdf9c` on `main`
- Paper: [Modular large language model agents for multi-task computational materials science, Commun. Mater. (2026)](https://doi.org/10.1038/s43246-025-00994-x)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants an LLM agent that coordinates materials databases and simulation tools.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "I want to ask an AI to look up TiO2 data online, then build a cell and run a quick MD."
- "Set up an LLM agent that coordinates the Materials Project, CrystaLLM and ASE molecular dynamics."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 5 MB of files) into `~/.cache/materials-skills/matsci-llm-agents` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. By default it also downloads the CrystaLLM v1 small model (285 MB, Zenodo (record 10642388)). Add `--no-weights` to skip.

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Platform

The authors state no operating system or GPU requirement, and this has not been tested.

## Also needed

The script does not fetch these. You provide them:

- An OpenAI API key and a Materials Project API key in a `.env` file, as the README describes.

## Setup

Needs `OPENAI_API` and `MP_API` keys in the environment.

The commands below install the requirements with numpy below 2.

```bash
conda create -n matllm python=3.10
conda activate matllm
sed 's/^numpy==2.2.0.*/numpy<2/' requirements.txt > requirements.adjusted.txt
pip install -r requirements.adjusted.txt
```

## Usage

```python
from agents import MatSciAgent
mat_sci_agent = MatSciAgent()
mat_sci_agent.invoke("Retrieve bond length and coordination information for TiO2. List your results.")
```

## Smallest run

**Light check, not the tool's main run.** One retrieval prompt. The agent's structure-generation and simulation tasks are separate runs.

The README's example is a single prompt to the agent, which needs the `OPENAI_API` and `MP_API` values in `.env`:

```python
from agents import MatSciAgent
mat_sci_agent = MatSciAgent()
prompt = "Retrieve bond length and coordination information for TiO2. List your results."
mat_sci_agent.invoke(prompt)
```

## Limitations

- The README says the framework uses GPT-3.5-turbo.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
