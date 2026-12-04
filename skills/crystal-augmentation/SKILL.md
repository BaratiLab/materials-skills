---
name: crystal-augmentation
description: Augment crystal structures for property models (AugLiChem) without leaking labels. Applies perturbation, rigid rotation, lattice-axis swap, translation, supercell and site removal to CIFs with a lineage table, checks composition, minimum distances and volume per child, and audits train/test splits at the parent level. Use before training GNNs or fingerprint models on small crystal datasets. numpy, ase.
---

# Crystal data augmentation (AugLiChem)

AugLiChem (Magar, Wang, Lorsung, Liang, Ramasubramanian, Li, Barati Farimani, arXiv 2111.15112; code at BaratiLab/AugLiChem) introduced augmentations for crystals and molecules and showed they improve
ML models, most of all GNNs. Crystal Twins (in `crystal-property-ml`) uses such transforms for self-supervised pretraining. Augmentation helps only if two things hold: the transform keeps the
label, and no copy of a test structure ends up in training. This skill makes the copies, records where each came from, and checks both.

## Workflow
1. **Split first** (`crystal-property-ml split` by chemical system, or your own split). Only training parents are augmented.
2. **Augment.** `python scripts/augment.py augment train_cifs/ --out aug/ --ops perturb,rotate,swap,translate --n 2 --sigma 0.05` writes children and `aug/lineage.csv`
   (child, parent, op, parameters, label_preserving). `supercell` and `remove` are available; `remove` changes composition and is marked not label-preserving (use it for robustness or pretraining, not for labelled regression).
3. **Check.** `check aug/ --lineage aug/lineage.csv --src train_cifs/` verifies composition, the minimum interatomic distance (default 0.7 A) and volume per atom (rigid operations must not change it).
4. **Audit.** `audit --train train_ids.csv --test test_ids.csv --lineage aug/lineage.csv` fails if any test structure is an augmented copy or has its parent in training.
5. Train with and without augmentation on the same split and compare with `materials-eval` (paired bootstrap); keep augmentation only if it helps on held-out data.

## Checks and limits
- Rotation, translation and axis swaps leave the crystal unchanged; they help only models that are not already invariant (many GNNs are). Say what the model is invariant to.
- Perturbations change the energy. For energy or force labels, perturbed copies need recomputed labels; for properties like band gap, keep sigma small (<= 0.05 A) and treat it as noise.
- Never put augmented copies in validation or test; report results on unaugmented test structures.
- Removing sites makes a different material; do not give the child the parent's label.

## Output format
```
Parents, operations and parameters, children per parent; check summary (failures)
Audit result; model metrics with and without augmentation on the same unaugmented test set
```
