---
name: graphene-rl
description: CNN surrogate and deep reinforcement learning agent that design graphene nanopores for water desalination. Use when the user wants nanopore designs for desalination from the published agent. Wraps the published tool at https://github.com/zcao0420/Graphene-RL.
---

# graphene-rl

CNN surrogate and deep reinforcement learning agent that design graphene nanopores for water desalination.

## Source

- Code: <https://github.com/zcao0420/Graphene-RL>
- Licence: MIT
- Paper: [Efficient water desalination with graphene nanopores obtained using artificial intelligence, npj 2D Mater. Appl. (2021)](https://doi.org/10.1038/s41699-021-00246-9)
- README read: 2026-12-08. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants nanopore designs for desalination from the published agent.

## Setup

```bash
git clone https://github.com/yuyangw/Graphene-RL-DQN.git
cd Graphene-RL-DQN
conda env create --name graphene-rl --file env.yml
conda activate graphene-rl
```
The clone URL is as printed in the README; the repository is also at BaratiLab/Graphene-RL.

## Usage

```bash
python cnn.py    # train the CNN
python main.py   # train the design agent
```

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, licence, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
