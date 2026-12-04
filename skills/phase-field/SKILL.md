---
name: phase-field
description: Simulate and measure phase segregation of a binary mixture with the Cahn-Hilliard equation. Spinodal vs metastable check, semi-implicit spectral simulation with snapshots, morphology statistics (area fraction, interface length, structure-factor length, free energy, mass conservation), coarsening exponent, and statistical comparison of a predicted field with a simulated one. Use for spinodal decomposition, polymer blends, alloys and checking ML surrogates of microstructure. numpy.
---

# Phase segregation (Cahn-Hilliard)

Deep Learning Phase Segregation (Barati Farimani, Gomes, Sharma, Lee, Pande, arXiv 1803.08993) trained a conditional generative network to map a dispersed binary mixture directly to its
segregated concentration field; the predictions conserve phase fraction, predict the phase transition and reproduce area, perimeter and free-energy distributions to 98 % accuracy.
The same quantities are how any microstructure surrogate should be judged. This skill generates the reference fields with a standard Cahn-Hilliard solver and computes those statistics.

## Workflow
1. **Regime.** `python scripts/phase.py spinodal --c0 0.2` (f = (c^2 - 1)^2/4: unstable for |c0| < 1/sqrt3, metastable up to 1, which needs nucleation and will not separate from small noise).
2. **Simulate references.** `simulate --n 128 --c0 0.0 --steps 4000 --dt 0.05 --snap 200 --seed 0 --out run.npz` (periodic, mobility and gradient energy 1, semi-implicit in time so large steps stay stable). Use several seeds.
3. **Measure.** `analyze run.npz` gives the plus-phase area fraction, interface length (pixel edges), a length scale from the first moment of the structure factor, the free energy, and the drift of the mean concentration (must be ~0).
4. **Coarsening.** `coarsen run.npz --from 0.3` fits L(t) ~ t^alpha over late snapshots; diffusive coarsening gives alpha = 1/3. Lower values mean the run is still early or the box is too small.
5. **Judge a surrogate.** `compare truth.npz pred.npz` reports relative errors of area fraction, interface length and free energy and the pixel agreement. For different noise realisations compare distributions over many seeds, not pixels.

## Checks and limits
- Conservation is the first check: a predicted field whose mean concentration differs from the input has violated the physics, whatever it looks like.
- The model is dimensionless (lengths in grid units, time in diffusive units); map to real systems through the interface width and mobility.
- 2D periodic boxes saturate once domains approach a quarter of the box; scale up before quoting exponents.
- No elasticity, hydrodynamics (which changes coarsening to alpha = 1 or 2/3 in fluids) or thermal noise in this solver.

## Output format
```
c0, regime, grid, dt, steps, seeds
Area fraction, interface length, length scale, free energy, mass drift (final and over time); coarsening exponent
Surrogate comparison: relative errors per statistic over seeds
```
