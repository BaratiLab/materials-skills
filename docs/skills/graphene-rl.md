---
title: graphene-rl
parent: Skills
nav_order: 26
---

# graphene-rl

CNN surrogate and deep reinforcement learning agent that design graphene nanopores for water desalination.

| Field | Value |
|---|---|
| Code | [BaratiLab/Graphene-RL](https://github.com/BaratiLab/Graphene-RL) |
| Pinned commit | `2e134d1a8c8c` on `main` |
| License | MIT |
| Paper | [Efficient water desalination with graphene nanopores obtained using artificial intelligence, npj 2D Mater. Appl. (2021)](https://doi.org/10.1038/s41699-021-00246-9) |
| Group | Nanoconfinement and membranes |
| README read | 2026-12-08 |

## When to use

Use this when the user wants nanopore designs for desalination from the published agent.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "Find a pore pattern in a carbon sheet that lets water through but keeps salt out."
- "Design graphene nanopores for desalination with reinforcement learning."

## Get the tool

Run `scripts/setup.sh` from this skill's folder (the folder that contains this `SKILL.md`). It clones the authors' repository (about 41 MB of files) into `~/.cache/materials-skills/graphene-rl` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs no packages. 

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory. If a command below clones the repository or downloads a model that the script already fetched, skip that line.

## Also needed

The script does not fetch these. You provide them:

- The README's clone URL (`yuyangw/Graphene-RL-DQN`) no longer exists and its `env.yml` is not in the repository; `requirements.txt` is.

## Setup

```bash
conda env create --name graphene-rl --file env.yml
conda activate graphene-rl
```
The README names `env.yml`, which is not in the repository; `requirements.txt` is.

## Usage

```bash
python cnn.py    # train the CNN
python main.py   # train the design agent
```

## Smallest run

The README documents no run smaller than the usage commands above.

---

Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. Follow the [README](https://github.com/BaratiLab/Graphene-RL#readme) if it differs. Skill source: [`skills/graphene-rl/SKILL.md`](https://github.com/BaratiLab/materials-skills/blob/main/skills/graphene-rl/SKILL.md).
