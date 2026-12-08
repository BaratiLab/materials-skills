---
name: my-new-skill
description: One sentence on what the published tool does. Use when the user asks to <task>. Wraps the published tool at <repository URL>.
metadata:
  internal: true   # hides the template from `npx skills add`; delete this line in your copy
---

# my-new-skill

One or two sentences on what the tool does, taken from its README.

## Source

- Code: <https://github.com/OWNER/REPO>
- License: as GitHub reports it (omit the line if none is declared)
- Paper: [Authors, venue, year](https://doi.org/...)
- README read: YYYY-MM-DD. Commands below are copied from it and were not executed by the maintainers of this repository.

## When to use

Use this when the user wants <task>.

## Setup

Copy the install commands from the README exactly. Note Python, CUDA and license requirements.

## Usage

Copy the run commands from the README exactly, with a line on what each produces if the README says.

## Limitations

- Only what the README or paper states: GPU needed, checkpoints on request, early development, valid input range.

## Instructions for the agent

- Use the published tool as described in its README; the README takes precedence over this page.
- Do not write substitute scripts. If the tool cannot run in the current environment (GPU, license, checkpoints), say so and give the user the commands.
- Report the tool's output as produced, and cite the paper above.
