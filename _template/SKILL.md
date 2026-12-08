---
name: my-new-skill
description: One sentence on what the published tool does. Use when the user asks to <verb> <thing>, mentions <keywords>, or provides <file type>. This skill points to the published tool at <repo URL>; it does not reimplement it.
metadata:
  internal: true   # hides the template from `npx skills add`; delete this line in your copy
---

# my-new-skill

One or two sentences on what the tool does, taken from its README.

## Source

- Code: <https://github.com/OWNER/REPO>
- Licence: as GitHub reports it (omit if none is declared)
- Paper: [Authors, venue, year](https://doi.org/...)

## When to use

Use this when the user wants <task>.

## Setup (from the repository README)

Copy the install commands from the README exactly. Note Python, CUDA and licence requirements.

## Run

Copy the run commands from the README exactly, with a line on what each produces.

## Caveats

- Anything the README states: GPU needed, checkpoints on request, early development, valid input range.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
