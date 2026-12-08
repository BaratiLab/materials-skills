---
name: matsci-llm-agents
description: Multi-agent LLM framework that retrieves data from the Materials Project and MatWeb, runs continuum simulations (cellular automata, Monte Carlo Potts), generates crystal structures with CrystaLLM and runs ASE molecular dynamics. Use when the user wants an LLM agent that coordinates materials databases and simulation tools. This skill points to the published tool at https://github.com/cakshat/MatSci-LLM-Agents; it does not reimplement it.
---

# matsci-llm-agents

Multi-agent LLM framework that retrieves data from the Materials Project and MatWeb, runs continuum simulations (cellular automata, Monte Carlo Potts), generates crystal structures with CrystaLLM and runs ASE molecular dynamics.

## Source

- Code: <https://github.com/cakshat/MatSci-LLM-Agents>
- Licence: MIT
- Paper: [Modular large language model agents for multi-task computational materials science](https://github.com/cakshat/MatSci-LLM-Agents)

## When to use

Use this when the user wants an LLM agent that coordinates materials databases and simulation tools.

## Setup (from the repository README)

Needs `OPENAI_API` and `MP_API` keys in the environment.
```bash
conda create -n matllm python=3.10
conda activate matllm
git clone https://github.com/cakshat/Multi-Agent-LLM-Framework-MatSci.git
cd Multi-Agent-LLM-Framework-MatSci
pip install -r requirements.txt
```

## Run

```bash
from agents import MatSciAgent
mat_sci_agent = MatSciAgent()
mat_sci_agent.invoke("Retrieve bond length and coordination information for TiO2. List your results.")
```

The clone URL is as printed in the README; the repository is listed on GitHub as cakshat/MatSci-LLM-Agents.

## Caveats

- The README says the framework uses GPT-3.5-turbo.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
