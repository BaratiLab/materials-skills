---
name: adsorb-agent
description: "An LLM agent that proposes and ranks adsorption configurations on catalytic surfaces; the repository also includes the algorithmic baseline `ocp-demo`. Use when the user needs the most stable adsorption configuration of an adsorbate on a surface. Wraps the published tool at https://github.com/hoon-ock/CatalystAIgent."
metadata:
  group: "Catalysis"
  order: 2
  tagline: "LLM agent that finds the most stable adsorption configuration on a surface"
  venue: "Digital Discovery 2026"
---

# adsorb-agent

An LLM agent that proposes and ranks adsorption configurations on catalytic surfaces; the repository also includes the algorithmic baseline `ocp-demo`.

## Source

- Code: <https://github.com/hoon-ock/CatalystAIgent>
- Pinned commit: `5629756f56e7adb9ee06441240cdd13f873ac2b1` on `main`
- Paper: [Adsorb-Agent: autonomous identification of stable adsorption configurations via a large language model agent (2026)](https://doi.org/10.1039/d5dd00298b)
- README read: 2026-12-08. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user needs the most stable adsorption configuration of an adsorbate on a surface.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Where on this stepped copper surface does hydrogen prefer to sit?"
- "Which site is the most stable for CO on this Pt surface? Have an LLM agent search adsorption configurations."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 1 MB of files) into `~/.cache/materials-skills/adsorb-agent` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Setup

Python 3.8+.
```bash
pip install -r requirements.txt
git clone https://github.com/hoon-ock/fairchem-forked.git   # adsorbate placement strategy used in the study
```

## Usage

```bash
python adsorb_agent.py --path adsorb_agent_config_file
```

Replace `adsorb_agent_config_file` with your configuration file. The README gives the `ocp-demo` baseline command separately.

## Smallest run

**Light check, not the tool's main run.** The baseline algorithmic approach that the README provides for comparison. It is not the LLM agent itself.

The README includes a baseline algorithmic approach for comparison:

```bash
python ocp_demo.py
python postprocess_ocpdemo.py --path result_save_path
```

## Limitations

- The README states the project is under construction and some features may change.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README; the README takes precedence over this page.
- To check an install before a long run, use the Smallest run section, and report it as a check of the installation, not as results from the tool; if the README documents none, say so instead of inventing one.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
