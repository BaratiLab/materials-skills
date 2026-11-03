# Wide-gap cubic binaries

- Target: experimental band gap >= 3 eV
- Modality: crystal
- Stage reached: **report**
- Candidates: 23 total, 4 active

## Funnel

| Stage | Dropped here | Gate rules |
|---|---|---|
| scope | 0 | - |
| generate | 0 | - |
| triage | 0 | density_g_cm3>=1.5; valid_structure==True |
| relax | 0 | - |
| predict | 19 | pred_value>=3.0 |
| report | 0 | - |

## Top 4 active candidates (by pred_value)

| id | representation | a_relaxed_A | a_seed | density_g_cm3 | energy_per_atom_eV | gap_expt_pred_std | pred_value |
|---|---|---|---|---|---|---|---|
| C0011 | MgO | 4.25191 | 4.212 | 3.095 | -5.982763 | 4.0182 | 3.9434 |
| C0003 | KF | 5.41512 | 5.347 | 2.18 | -4.195107 | 4.781 | 5.865 |
| C0001 | LiF | 4.07239 | 4.026 | 2.281 | -4.834456 | 4.6407 | 6.0659 |
| C0002 | NaF | 4.68758 | 4.634 | 2.421 | -4.314803 | 4.7437 | 6.197 |

## Why candidates were dropped (first 10)

- C0004 at predict: pred_value=2.2212 fails pred_value>=3.0
- C0005 at predict: pred_value=1.9556 fails pred_value>=3.0
- C0006 at predict: pred_value=2.9341 fails pred_value>=3.0
- C0007 at predict: pred_value=2.3601 fails pred_value>=3.0
- C0008 at predict: pred_value=2.7498 fails pred_value>=3.0
- C0009 at predict: pred_value=2.723 fails pred_value>=3.0
- C0010 at predict: pred_value=2.7277 fails pred_value>=3.0
- C0012 at predict: pred_value=2.3986 fails pred_value>=3.0
- C0013 at predict: pred_value=2.4173 fails pred_value>=3.0
- C0014 at predict: pred_value=2.9128 fails pred_value>=3.0

## Provenance (ledger)

- 2026-11-02T22:45:32 init name=Wide-gap cubic binaries target=experimental band gap >= 3 eV modality=crystal
- 2026-11-02T22:45:33 add stage=generate file=candidates.csv added=23 duplicates=0 empty=0 source=hand-written list of cubic binaries
- 2026-11-02T22:45:33 advance from=scope to=generate
- 2026-11-02T22:45:33 advance from=generate to=triage
- 2026-11-02T22:45:35 record stage=triage file=collected.csv matched=23 unmatched=0 columns=['density_g_cm3', 'valid_structure']
- 2026-11-02T22:45:35 collect stage=triage files=23 fields={'density_g_cm3': 'density_g_cm3', 'valid_structure': 'valid'}
- 2026-11-02T22:45:35 gate stage=triage rules=['density_g_cm3>=1.5', 'valid_structure==True'] kept=23 dropped=0
- 2026-11-02T22:45:35 advance from=triage to=relax
- 2026-11-02T22:46:24 record stage=relax file=collected.csv matched=23 unmatched=0 columns=['a_relaxed_A', 'energy_per_atom_eV']
- 2026-11-02T22:46:24 collect stage=relax files=23 fields={'energy_per_atom_eV': 'after.energy_per_atom_eV', 'a_relaxed_A': 'lattice_A.0'}
- 2026-11-02T22:46:24 advance from=relax to=predict
- 2026-11-02T22:46:26 record stage=predict file=pred.csv matched=23 unmatched=0 columns=['gap_expt_pred_std', 'pred_value']
- 2026-11-02T22:46:29 gate stage=predict rules=['pred_value>=3.0'] kept=4 dropped=19
- 2026-11-02T22:46:30 advance from=predict to=report

## Caveats

- Screening rules, machine-learned predictions and universal-potential energies are filters, not evidence; confirm top candidates with DFT and experiment.
- Numbers come from the scripts of each skill; see the ledger for files and settings.
