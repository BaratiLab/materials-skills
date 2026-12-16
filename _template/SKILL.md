---
name: my-new-skill
description: "One sentence on what the published tool does. Use when the user asks to <task>. Wraps the published tool at <repository URL>."
metadata:
  internal: true   # hides the template from `npx skills add`; replace this line with the four below in your copy
  group: "Name of an existing group, or a new one"
  order: 27
  tagline: "A short description for the tables"
  venue: "Journal Year"
---

# my-new-skill

One or two sentences on what the tool does, taken from its README.

## Source

- Code: <https://github.com/OWNER/REPO>
- License: as GitHub reports it (omit the line if none is declared)
- Paper: [Authors, venue, year](https://doi.org/...)
- Pinned commit: `FULL_SHA` on `BRANCH`
- README read: YYYY-MM-DD. Commands below are copied from it, without the clone step that the setup script performs, and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants <task>.

## Example requests

Describe the task in plain language; you do not need to name the skill.

- "A request a scientist might type, without the skill's name."
- "A second request, in different words."

## Get the tool

Run the script in this skill's folder. It clones the authors' repository into `~/.cache/materials-skills/my-new-skill` (or `$MATERIALS_SKILLS_HOME`), checks out the pinned commit and prints the path. It installs nothing.

```bash
sh scripts/setup.sh
```

Run the setup and usage commands below from that directory.

## Platform

The operating system and GPU the tool needs, as its own files state, and whether it has been run.

## Setup

Copy the install commands from the README exactly. Note Python, CUDA and license requirements.

## Usage

Copy the run commands from the README exactly, with a line on what each produces if the README says.

## Smallest run

The lightest check or example the README documents (a test suite, a demo notebook, a dry run). Start with a bold line saying what the run is and what it does not exercise. If the README documents none, write: The README documents no run smaller than the usage commands above.

## Limitations

- Only what the README or paper states: GPU needed, checkpoints on request, early development, valid input range.

## Instructions for the agent

- Run `scripts/setup.sh` first to get the published tool, then use it as described in its README. Where this page gives a setup step or a script, use that.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
