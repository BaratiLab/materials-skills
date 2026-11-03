---
name: additive-manufacturing
description: Screen laser powder-bed fusion (LPBF) process parameters and lint 3D-printer G-code. Solves the Rosenthal moving-point-source melt pool (length, width, depth), reports volumetric energy density, keyhole number and Peclet number, flags keyhole and lack-of-fusion risk, and maps a power-speed process window for 316L, 17-4PH, Ti-6Al-4V, IN718, IN625, AlSi10Mg and Cu. Checks G-code for cold extrusion, build-volume violations, feed limits, missing units and end sequences. Use for defect-regime prediction, parameter selection before a build, and as the physics baseline for learned melt-pool and defect models (MeltpoolNet, AdditiveLLM, spatter models) and LLM-driven printer control (LLM-3D Print, Image2Gcode).
---

# Additive manufacturing: process window and G-code checks

The lab's additive-manufacturing work predicts melt pool geometry and defects (MeltpoolNet, AdditiveLLM, diffusion-based melt pool surrogates, spatter models) and lets language models
monitor and drive printers (LLM-3D Print, Image2Gcode, agentic alloy evaluation). Those models need a physical baseline and a safety net. This skill is both: an analytic melt pool with
published defect heuristics, and a linter that stops an agent from sending unsafe G-code.

## Workflow
1. **Pick the material and say where the numbers come from.** `python scripts/am.py materials` lists the starting properties. They are rounded handbook values; replace `k` (effective conductivity),
   `cp` and the absorptivity with measured ones whenever you have them. Absorptivity is the largest uncertainty (0.08 for copper at 1 um, 0.4 for steel).
2. **One parameter set.**
   ```bash
   python scripts/am.py meltpool 316L --power 200 --speed 800 --layer 30 --hatch 100
   ```
   Returns length, width and depth (um), volumetric energy density (J/mm3), keyhole number Ke, Peclet number, lack-of-fusion index and the regime. Keyhole is flagged at Ke > 6 (adjustable with
   `--ke-threshold`); lack of fusion when (h/W)^2 + (t/(D+t))^2 > 1.
3. **A window.**
   ```bash
   python scripts/am.py window Ti-6Al-4V --power 100 400 --speed 300 2000 --n 8 --csv-out map.csv
   ```
   Prints a power-speed map (`.` conduction, `K` keyhole, `L` lack of fusion) and writes the grid. Choose parameters inside the `.` band and away from its edges.
4. **G-code before it reaches a printer.**
   ```bash
   python scripts/am.py gcode part.gcode --bed 220 220 250 --max-feed 12000
   ```
   Exits 1 on errors: cold extrusion, hotend above 300 C, bed above 120 C, moves outside the build volume, non-positive feed. Warns on missing units or positioning mode, unknown commands,
   a first layer outside 0.05-0.5 mm and a missing end sequence. An agent must not run a file that fails.
5. **Hand off** `width_um`, `depth_um`, `keyhole_number`, `regime` to `materials-pipeline record`, and compare against a learned model with `materials-eval`.

## Checks and limits
- The Rosenthal solution uses constant properties and a point source. It overestimates width and depth near the source, cannot show a keyhole by its geometry (depth/width is always about 0.5), and ignores
  powder, Marangoni flow and recoil pressure. It places the window; it does not replace a single-track experiment.
- The keyhole and lack-of-fusion rules are literature heuristics, tuned for particular machines and alloys. Check them against cross-sections of your own tracks.
- Pool length is reported but not used to predict balling: the analytic length is too long to be a reliable instability criterion.
- Volumetric energy density alone is a poor predictor; two parameter sets with equal energy density can sit in different regimes.
- The G-code linter knows common Marlin-style commands; it cannot know your printer's firmware limits.

## Output format
```
Material, source of properties, absorptivity used
Parameters: P, v, layer, hatch
Melt pool L / W / D, VED, Ke, Peclet, regime and flags
Window map (if requested); G-code verdict with issues
```

## References
- `references/materials.json`: property table with its caveats.
