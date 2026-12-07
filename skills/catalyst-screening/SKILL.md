---
name: catalyst-screening
description: Screen heterogeneous catalysts for a named reaction (ORR, NRR, CO2RR, HER) from adsorption energies. Applies Catalyst-Agent's descriptor windows (*OH, *N/*N2, *CO/*H, formation energy) per material and facet, gives ORR limiting potentials and HER free energies, and proposes strain or dopant nudges for near misses with a trial log. Use after catalyst-adsorption or AdsorbML energies exist. Standard library; ase for modify.
---

# Reaction-specific catalyst screening

Catalyst-Agent (Chandrasekhar, Ock, Barati Farimani, arXiv 2603.01311; code at BaratiLab/Catalyst_agent) is an LLM agent that retrieves bulk structures, cuts facets, evaluates
adsorption energies with a universal potential (fairchem AdsorbML with UMA) and, when a surface misses the target, applies small strain or a surface dopant and tries again. The agent
reasons; the numbers it gates on are simple windows on adsorption energies. This skill is that deterministic layer: the windows, the pass/fail logic, the thermodynamics behind ORR and HER,
the direction of a strain or dopant nudge, and a log of every trial so that a success after five modifications is reported as such.

## Workflow
1. **Pick the reaction and read its windows.** `python scripts/screen.py targets --reaction CO2RR`. Shipped windows (`references/reactions.json`, all eV, electronic adsorption energies):
   ORR `E_OH` 0.9 to 1.1 (vs H2O and H2); CO2RR `E_CO` -0.82 to -0.52, `E_H` >= +0.33, formation energy < -0.1 eV/atom; NRR `E_N - E_N2` > 0 plus an `E_N` window you set (the agent's NRR log used -2.0 to -0.5, `--set E_N=-2.0:-0.5`);
   HER `dG_H` within +-0.2. Override with `--set NAME=lo:hi` and say so in the report.
2. **Get energies** for each material and facet from one calculator: `catalyst-adsorption energy` (EMT or MACE-MP) or AdsorbML/UMA as in the paper. Put them in a CSV with columns
   `material, facet, E_OH` (or `E_N, E_N2`; `E_CO, E_H, formation_energy_eV_atom`; `E_H` or `dG_H`). Never mix calculators in one table.
3. **Screen.** `python scripts/screen.py screen energies.csv --reaction CO2RR --out screened.csv` marks each row pass/fail with the reason ("E_H=+0.237 below +0.33, binds too strongly"),
   keeps the best facet per material, and lists near misses within 0.3 eV. A missing descriptor fails the row.
4. **Interpret with thermodynamics** where it exists. ORR: `python scripts/screen.py orr --g-oh 0.8` gives step free energies, limiting potential and overpotential from the
   computational hydrogen electrode (scaling `dG_OOH = dG_OH + 3.2`, `dG_O = 2 dG_OH` unless given; `--from-electronic` adds ZPE-TS corrections). HER: `her --e-h -0.25` gives `dG_H = E_H + 0.24`.
5. **Nudge the near misses** (Catalyst-Agent's loop). `suggest --reaction ORR --set-value E_OH=1.25` says which way to move binding and by how much; `modify slab.cif --strain 0.02 --dope Ti:Zr --out new.cif`
   applies in-plane strain (positive = compressive, the paper's sign) and replaces the top-most atom of an element. Recompute the energies, then `trial log.jsonl --material ... --run N --change "..." --set-value ...`.
   One knob per run, smallest first (1-2 % strain before doping), and stop after a fixed budget (the logged CO2RR campaigns went up to ten runs, Run 0 to Run 9; the paper reports 1.40-3.41 trials per successful material on average).
6. **Report** with the output format below and record `pass`, the descriptors and the number of runs with `materials-pipeline record`.

## Checks and limits
- Windows are descriptors for triage, not activity. They ignore kinetics, solvation, applied potential, coverage, surface reconstruction and stability under bias.
- The ORR window in Catalyst-Agent is on the electronic energy `E_OH`; the volcano top from `orr` is on the free energy `dG_OH` (about 0.86 eV with scaling). They differ by the ZPE-TS term (~0.35 eV), so do not compare them directly.
- Oxide facet energies in the agent's ORR log span -7.9 to +2.3 eV (ZrO2 alone -7.9 to +0.95 across facets); large negative values usually signal a reconstructed or unphysical termination. Check the relaxed structure before believing an outlier.
- A pass after strain or doping is a hypothesis about a modified surface; report the change, its size and the run count. The logs apply up to +8.5 % strain; treat anything above ~3-5 % as a direction, not a design.
- d-band reasoning (compressive weakens binding on late transition metals) is a heuristic; the trial log, not the heuristic, decides.
- Universal potentials (UMA, MACE-MP) are not DFT; differences under ~0.1-0.2 eV between candidates are within method error. Confirm the shortlist with DFT.

## Output format
```
Reaction, windows (and any overrides), calculator and adsorbate references
Table: material, facet, descriptors, pass/fail, reason
Near misses with the suggested nudge; trial log (run, change, values, pass) for modified surfaces
ORR U_L / HER dG_H where computed; shortlist; limits that apply
```

<!-- where-this-fits:start (generated by tools/make_fit_sections.py) -->
## Where this fits

- `catalyst` flow, **screen** stage (fills `distance_to_window_eV`): comes after `catalyst-adsorption`, `adsorption-energy-ml` (adsorb); hands on to `simulation-input-lint`, `materials-eval` (validate).
- **scope** stage of the `catalyst` flow.

The `materials-pipeline` skill lists the flows (`pipeline.py stages`) and this ladder (`pipeline.py checks`).
<!-- where-this-fits:end -->
