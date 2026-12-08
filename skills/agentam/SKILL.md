---
name: agentam
description: MCP server giving an LLM agent access to CFD-trained polynomial surrogates of spatter and melt pool geometry for SS316L laser powder bed fusion; assigns a defect regime and searches for low-spatter parameters. Use when the user wants LPBF process parameters for SS316L with spatter and defect awareness. This skill points to the published tool at https://github.com/BaratiLab/AgentAM; it does not reimplement it.
---

# agentam

MCP server giving an LLM agent access to CFD-trained polynomial surrogates of spatter and melt pool geometry for SS316L laser powder bed fusion; assigns a defect regime and searches for low-spatter parameters.

## Source

- Code: <https://github.com/BaratiLab/AgentAM>
- Licence: MIT
- Paper: [Ajenifujah, Barati Farimani, AgentAM (preprint)](https://github.com/BaratiLab/AgentAM)

## When to use

Use this when the user wants LPBF process parameters for SS316L with spatter and defect awareness.

## Setup (from the repository README)

```bash
python -m pip install -r requirements.txt
```

## Run

```json
{ "mcpServers": { "agentam": { "command": "python", "args": ["/path/to/AgentAM/server/server.py"] } } }
```

Add the above to your MCP client configuration. Reproduce the evaluation from `eval/` with `python cv_validation.py --server_py ../server/server.py`.

## Caveats

- Valid only for SS316L in P = 160-430 W and V = 100-1500 mm/s; inputs outside the range are clamped and the clamping is reported.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
