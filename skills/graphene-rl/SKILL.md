---
name: graphene-rl
description: CNN surrogate and deep reinforcement learning agent that design graphene nanopores for water desalination. Use when the user wants nanopore designs for desalination from the published agent. This skill points to the published tool at https://github.com/zcao0420/Graphene-RL; it does not reimplement it.
---

# graphene-rl

CNN surrogate and deep reinforcement learning agent that design graphene nanopores for water desalination.

## Source

- Code: <https://github.com/zcao0420/Graphene-RL>
- Licence: MIT
- Paper: [Efficient water desalination with graphene nanopores obtained using artificial intelligence](https://github.com/zcao0420/Graphene-RL)

## When to use

Use this when the user wants nanopore designs for desalination from the published agent.

## Setup (from the repository README)

```bash
git clone https://github.com/yuyangw/Graphene-RL-DQN.git
cd Graphene-RL-DQN
conda env create --name graphene-rl --file env.yml
conda activate graphene-rl
```
The clone URL is as printed in the README; the repository is also at BaratiLab/Graphene-RL.

## Run

```bash
python cnn.py    # train the CNN
python main.py   # train the design agent
```

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
