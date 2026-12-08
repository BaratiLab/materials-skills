---
name: adsorb-agent
description: An LLM agent that proposes and ranks adsorption configurations on catalytic surfaces; the repository also includes the algorithmic baseline `ocp-demo`. Use when the user needs the most stable adsorption configuration of an adsorbate on a surface. This skill points to the published tool at https://github.com/hoon-ock/CatalystAIgent; it does not reimplement it.
---

# adsorb-agent

An LLM agent that proposes and ranks adsorption configurations on catalytic surfaces; the repository also includes the algorithmic baseline `ocp-demo`.

## Source

- Code: <https://github.com/hoon-ock/CatalystAIgent>
- Paper: [Adsorb-Agent: autonomous identification of stable adsorption configurations via an LLM agent](https://github.com/hoon-ock/CatalystAIgent)

## When to use

Use this when the user needs the most stable adsorption configuration of an adsorbate on a surface.

## Setup (from the repository README)

Python 3.8+.
```bash
pip install -r requirements.txt
git clone https://github.com/hoon-ock/fairchem-forked.git   # adsorbate placement strategy used in the study
```

## Run

```bash
python adsorb_agent.py --path adsorb_agent_config_file
```

Replace `adsorb_agent_config_file` with your configuration file. The README gives the `ocp-demo` baseline command separately.

## Caveats

- The README states the project is under construction and some features may change.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
