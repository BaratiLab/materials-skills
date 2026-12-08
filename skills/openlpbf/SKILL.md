---
name: openlpbf
description: Open-source simulation of laser powder bed fusion from part file to build record: pre-processing, part-scale thermal history and distortion, melt-pool fast tiers with a process map, and powder spreading. Use when the user wants LPBF simulation from an STL part. This skill points to the published tool at https://github.com/BaratiLab/openlpbf; it does not reimplement it.
---

# openlpbf

Open-source simulation of laser powder bed fusion from part file to build record: pre-processing, part-scale thermal history and distortion, melt-pool fast tiers with a process map, and powder spreading.

## Source

- Code: <https://github.com/BaratiLab/openlpbf>
- Licence: MIT
- Paper: [OpenLPBF, open-source laser powder bed fusion simulation](https://github.com/BaratiLab/openlpbf)

## When to use

Use this when the user wants LPBF simulation from an STL part.

## Setup (from the repository README)

```bash
pip install -e ".[dev]"
pytest
```

## Run

```python
import trimesh
import openlpbf as ol
params = ol.ProcessParams(power=200.0, speed=0.8, hatch_spacing=100e-6, layer_thickness=40e-6)
build = ol.Build("eos_m290", "316L", params).from_mesh(trimesh.load("part.stl"))
record = build.run()
```

All quantities are SI. Every result carries a `tier` field naming the model that produced it.

## Caveats

- Early development (0.1.0.dev0). Several models are not yet validated; chamber gas flow and spatter are not implemented. Read the limits in the README.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
