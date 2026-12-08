---
name: adsorb-agent
description: An LLM agent that proposes and ranks adsorption configurations on catalytic surfaces; the repository also includes the algorithmic baseline `ocp-demo`. Use when the user needs the most stable adsorption configuration of an adsorbate on a surface. Wraps the published tool at https://github.com/hoon-ock/CatalystAIgent.
---

# adsorb-agent

An LLM agent that proposes and ranks adsorption configurations on catalytic surfaces; the repository also includes the algorithmic baseline `ocp-demo`.

## Source

- Code: <https://github.com/hoon-ock/CatalystAIgent>
- Paper: [Adsorb-Agent: autonomous identification of stable adsorption configurations via a large language model agent (2026)](https://doi.org/10.1039/d5dd00298b)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user needs the most stable adsorption configuration of an adsorbate on a surface.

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

## Limitations

- The README states the project is under construction and some features may change.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
