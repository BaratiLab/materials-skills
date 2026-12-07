---
title: "catalyst-screening"
parent: "Discover: catalysts"
grand_parent: Tutorials
nav_order: 3
---

# Tutorial: Catalyst-Agent (reaction windows, limiting potentials and modification trials)

**Skill:** [`catalyst-screening`](https://github.com/BaratiLab/materials-skills/tree/main/skills/catalyst-screening) · **Paper:**
- Achuth Chandrasekhar, Janghoon Ock, Amir Barati Farimani, *Catalyst-Agent: Autonomous heterogeneous catalyst screening with an LLM Agent*, arXiv 2026, [arXiv:2603.01311](https://arxiv.org/abs/2603.01311) · code: [BaratiLab/Catalyst_agent](https://github.com/BaratiLab/Catalyst_agent)

Catalyst-Agent retrieves bulk structures, cuts facets, computes adsorption energies with a universal potential (AdsorbML with UMA) and, when a surface misses the target, applies a small strain or a surface dopant and tries again. The numbers it gates on are windows on adsorption energies. This skill applies those windows, adds the thermodynamics behind ORR and HER, says which way to nudge a near miss and logs every trial. The energies below are the values Catalyst-Agent reported in its CO2RR run (`CO2RR.txt` in the code repository); no calculation was repeated here.

## Use cases
- **Reaction triage:** pass/fail per material and facet with the reason
- **ORR and HER:** limiting potential, overpotential and dG_H from adsorption energies
- **Near misses:** direction and size of the change needed, strain and dopant applied to a slab, a trial log

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/catalyst-screening ~/.claude/skills/   # or: npx skills add ./ --skill catalyst-screening
pip install ase    # only for `modify`
cd skills/catalyst-screening
cp -r ../../docs/tutorials/data/catalyst-screening/. .    # the tutorial's input files
```
Inputs used below (`co2rr.csv`) are in [`docs/tutorials/data/catalyst-screening/`](data/catalyst-screening/).

## 1. Read the windows
```bash
python scripts/screen.py targets --reaction CO2RR
```
```
{
 "CO2RR": {
  "name": "CO2 reduction beyond CO (selectivity against HER)",
  "descriptors": {
   "E_CO": {
    "adsorbate": "*CO",
    "min": -0.82,
    "max": -0.52,
    "reference": "CO"
   },
   "E_H": {
    "adsorbate": "*H",
    "min": 0.33,
    "max": null,
    "reference": "1/2 H2"
   },
   "formation_energy_eV_atom": {
    "adsorbate": null,
    "min": null,
    "max": -0.1,
    "reference": "elemental phases"
   }
  },
  "note": "*CO must bind moderately (to be reduced further, not poison) while *H binds weakly enough to suppress hydrogen evolution; formation energy < -0.1 eV/atom removes obviously unstable phases."
 }
}
```

## 2. Screen the surfaces
`co2rr.csv` holds four A3B intermetallics with the CO*, H* and formation energies Catalyst-Agent reported ([`CO2RR.txt`](https://github.com/BaratiLab/Catalyst_agent/blob/main/CO2RR.txt) in its repository; real values).

```bash
python scripts/screen.py screen co2rr.csv --reaction CO2RR --out screened.csv
```
```
{
 "reaction": "CO2RR",
 "windows": {
  "E_CO": [
   -0.82,
   -0.52
  ],
  "E_H": [
   0.33,
   null
  ],
  "formation_energy_eV_atom": [
   null,
   -0.1
  ]
 },
 "rows": 4,
 "rows_pass": 3,
 "materials": 4,
 "materials_with_a_passing_facet": [
  "Pb3Y",
  "Sn3Sc",
  "Sn3Y"
 ],
 "near_misses": [
  {
   "material": "Tl3La",
   "facet": "111",
   "distance_eV": 0.0931,
   "why": "E_H=+0.237 below +0.33 (binds too strongly)"
  }
 ],
 "caveat": "descriptor windows triage surfaces; they do not predict activity, stability under bias or selectivity",
 "out": "screened.csv"
}
```

## 3. Nudge the near miss
Tl3La(111) binds H slightly too strongly.

```bash
python scripts/screen.py suggest --reaction CO2RR --set-value E_CO=-0.613 --set-value E_H=0.2369 --set-value formation_energy_eV_atom=-0.347  # output trimmed to the keys shown
```
```
{
 "pass": false,
 "reasons": [
  "E_H=+0.237 below +0.33 (binds too strongly)"
 ],
 "advice": [
  {
   "descriptor": "E_H",
   "move": "weaken binding",
   "by_eV": 0.093,
   "try": "compressive strain (positive strain here) or a more noble (later, filled-d) dopant"
  }
 ],
 "conflict": false
}
```

Catalyst-Agent applied +5 % compressive strain and recomputed: CO* -0.619, H* +0.3315. Log both runs:

```bash
python scripts/screen.py trial trials.jsonl --reaction CO2RR --material Tl3La --facet 111 --run 0 --set-value E_CO=-0.613 --set-value E_H=0.2369 --set-value formation_energy_eV_atom=-0.347  # output trimmed to the keys shown
```
```
{
 "run": 0,
 "pass": false,
 "reasons": [
  "E_H=+0.237 below +0.33 (binds too strongly)"
 ]
}
```
```bash
python scripts/screen.py trial trials.jsonl --reaction CO2RR --material Tl3La --facet 111 --run 1 --change "+5% compressive" --set-value E_CO=-0.619 --set-value E_H=0.3315 --set-value formation_energy_eV_atom=-0.347  # output trimmed to the keys shown
```
```
{
 "run": 1,
 "change": "+5% compressive",
 "pass": true,
 "runs_for_this_surface": 2,
 "first_pass_run": 1
}
```

To make the strained slab yourself: `python scripts/screen.py modify slab.cif --strain 0.05 --out slab_c5.cif` (positive is compressive, as in the paper), then recompute the energies with the same calculator.

## 4. ORR thermodynamics
A Pt-like free energy of *OH, with the scaling relations filling in *O and *OOH:

```bash
python scripts/screen.py orr --g-oh 0.8
```
```
{
 "dG_OH": 0.8,
 "dG_O": 1.6,
 "dG_OOH": 4.0,
 "step_dG_eV_at_0V": {
  "O2 -> *OOH": -0.92,
  "*OOH -> *O": -2.4,
  "*O -> *OH": -0.8,
  "*OH -> H2O": -0.8
 },
 "limiting_potential_V": 0.8,
 "overpotential_V": 0.43,
 "potential_determining_step": "*OH -> H2O",
 "side": "binds too strongly (removal of *OH limits)",
 "assumed": [
  "dG_OOH = dG_OH + 3.2 (scaling)",
  "dG_O = 2 dG_OH (scaling)"
 ],
 "corrections": "inputs taken as free energies",
 "volcano_top": "with scaling only, U_L peaks near 0.86 V at dG_OH = 0.86 eV"
}
```

The ORR window in Catalyst-Agent (0.9 to 1.1 eV) is on the electronic energy E_OH; `orr` works on free energies (add ~0.35 eV with `--from-electronic`). Do not compare the two directly.

## Limits
- Windows triage surfaces; they do not predict activity, selectivity or stability under bias.
- A pass after strain or doping is a hypothesis about a modified surface; report the change and the run count.
- Universal potentials are not DFT; confirm a shortlist with DFT.

<!-- own-data:start (generated by tools/make_own_data_sections.py) -->
## Use your own data

- **What each command reads:** a CSV of computed binding energies.
- **Names that are fixed:** `material` (and usually `facet`), then one column per descriptor named as in `screen.py targets --reaction <name>` (for example `E_CO`, `E_H`, `formation_energy_eV_atom`); override a window with `--set E_H=0.3:`.
- **In the pipeline:** In a project, this skill fills the **screen** stage of the `catalyst` flow (columns `distance_to_window_eV`). Bring its output into the candidates table with `pipeline.py record` (CSV) or `collect` (JSON), then gate on it; the stage's requirements are printed by `pipeline.py status`. The skill's `SKILL.md` lists every flow it appears in.
- **The files in this tutorial:** the inputs shown are examples of the formats above. Where an input was produced by a simulation, the script in [`experiments/`](../../experiments/) that made it is only an example producer; any code that writes the same columns works.
<!-- own-data:end -->
