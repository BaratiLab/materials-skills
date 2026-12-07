#!/usr/bin/env python3
"""Crystal data augmentation (AugLiChem): label-preserving transforms with lineage, structural checks, and a parent-level leakage audit.

  augment  python augment.py augment data/ --out aug/ --ops perturb,rotate,swap,translate --n 2 [--sigma 0.05] [--seed 0]
           every CIF in data/ -> transformed copies plus aug/lineage.csv (child, parent, op, parameters, label_preserving)
  check    python augment.py check aug/ --lineage aug/lineage.csv [--min-dist 0.7]
           composition kept, minimum interatomic distance, volume change, per child
  audit    python augment.py audit --train train.csv --test test.csv [--lineage aug/lineage.csv]
           test structures whose parent (or a sibling) is in training

Operations: perturb (random displacement, rms sigma A), rotate (rigid rotation of cell and atoms), swap (permute lattice vectors), translate (shift all fractional
coordinates), supercell (2x1x1 etc.), remove (delete a fraction of sites: changes composition, not label-preserving). numpy and ase.
"""
import argparse, csv, glob, json, os, sys


def need():
    try:
        import numpy as np
        from ase.io import read, write
        return np, read, write
    except ImportError: raise ValueError("numpy and ase are required: pip install numpy ase")


def op(a, name, rng, sigma=0.05, frac=0.05, rep=(2, 1, 1)):
    np, _, _ = need(); b = a.copy()
    if name == "perturb":
        d = rng.normal(scale=sigma, size=b.positions.shape); b.positions += d; return b, {"sigma_A": sigma}, True
    if name == "rotate":
        q = rng.normal(size=4); q /= np.linalg.norm(q); w, x, y, z = q
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        b.set_cell(b.cell.array @ R.T, scale_atoms=False); b.positions = b.positions @ R.T; return b, {"rotation": R.round(6).tolist()}, True
    if name == "swap":
        p = list(rng.permutation(3))
        while p == [0, 1, 2]: p = list(rng.permutation(3))
        f = b.get_scaled_positions()[:, p]; b.set_cell(b.cell.array[p], scale_atoms=False); b.set_scaled_positions(f); return b, {"axes": [int(i) for i in p]}, True
    if name == "translate":
        t = rng.random(3); b.set_scaled_positions((b.get_scaled_positions() + t) % 1.0); return b, {"shift_frac": t.round(6).tolist()}, True
    if name == "supercell": return b.repeat(rep), {"repeat": list(rep)}, True
    if name == "remove":
        k = max(1, int(round(frac * len(b))))
        if k >= len(b): raise ValueError("cannot remove every site")
        idx = sorted(rng.choice(len(b), size=k, replace=False), reverse=True)
        for i in idx: del b[int(i)]
        return b, {"removed": k}, False
    raise ValueError(f"unknown operation '{name}'")


def augment(src, out, ops, n=1, sigma=0.05, seed=0, frac=0.05):
    np, read, write = need(); rng = np.random.default_rng(seed); os.makedirs(out, exist_ok=True); lin = []
    files = sorted(glob.glob(os.path.join(src, "*.cif"))) if os.path.isdir(src) else [src]
    if not files: raise ValueError(f"no CIF files in {src}")
    for f in files:
        a = read(f); parent = os.path.splitext(os.path.basename(f))[0]
        for o in ops:
            for k in range(n if o not in ("supercell",) else 1):
                b, par, keep = op(a, o, rng, sigma, frac); child = f"{parent}__{o}{k}"; write(os.path.join(out, child + ".cif"), b)
                lin.append({"child": child, "parent": parent, "op": o, "params": json.dumps(par), "label_preserving": int(keep)})
    with open(os.path.join(out, "lineage.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lin[0]), lineterminator="\n"); w.writeheader(); w.writerows(lin)
    return {"parents": len(files), "children": len(lin), "ops": ops, "out": out, "lineage": os.path.join(out, "lineage.csv"),
            "rule": "split parents first, then augment the training parents only; children inherit the parent's label only if label_preserving = 1"}


def mindist(a):
    np, _, _ = need()
    if len(a) < 2: return float("inf")
    d = a.get_all_distances(mic=True); d[np.diag_indices_from(d)] = np.inf; return float(d.min())


def check(folder, lineage, src=None, min_dist=0.7):
    np, read, _ = need(); rows = list(csv.DictReader(open(lineage))); out = []; srcdir = src or folder
    for r in rows:
        c = read(os.path.join(folder, r["child"] + ".cif")); par_path = os.path.join(srcdir, r["parent"] + ".cif")
        p = read(par_path) if os.path.exists(par_path) else None
        same = p is not None and sorted(c.get_chemical_formula("hill", empirical=True)) == sorted(p.get_chemical_formula("hill", empirical=True)) and c.get_chemical_formula(empirical=True) == p.get_chemical_formula(empirical=True)
        md = mindist(c); dv = (c.get_volume() / len(c)) / (p.get_volume() / len(p)) - 1 if p is not None else None
        out.append({"child": r["child"], "op": r["op"], "composition_kept": bool(same) if p is not None else None, "min_dist_A": round(md, 3), "volume_per_atom_change": round(dv, 6) if dv is not None else None,
                    "ok": md >= min_dist and (same or r["label_preserving"] == "0")})
    bad = [o for o in out if not o["ok"]]
    return {"children": len(out), "failed": len(bad), "failures": bad[:10], "min_dist_threshold_A": min_dist,
            "note": "rigid operations (rotate, swap, translate, supercell) must leave volume per atom and composition unchanged; perturbations must not push atoms closer than the threshold"}


def audit(train, test, lineage=None):
    par = {}
    if lineage:
        for r in csv.DictReader(open(lineage)): par[r["child"]] = r["parent"]
    root = lambda x: par.get(x, x.split("__")[0])
    ids = lambda p: [r.get("id") or r.get("child") or r.get("name") for r in csv.DictReader(open(p))]
    tr, te = ids(train), ids(test)
    if None in tr or None in te: raise ValueError("train and test CSVs need an id (or child/name) column")
    trp = {root(x) for x in tr}; leak = [x for x in te if root(x) in trp]; aug_in_test = [x for x in te if root(x) != x]
    return {"train": len(tr), "test": len(te), "test_with_parent_in_train": len(leak), "examples": leak[:5], "augmented_structures_in_test": len(aug_in_test), "clean": not leak and not aug_in_test,
            "rule": "augmented copies belong to training only; a test structure whose parent was augmented into training is leaked"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("augment"); s.add_argument("src"); s.add_argument("--out", required=True); s.add_argument("--ops", default="perturb,rotate,swap,translate"); s.add_argument("--n", type=int, default=1)
    s.add_argument("--sigma", type=float, default=0.05); s.add_argument("--frac", type=float, default=0.05); s.add_argument("--seed", type=int, default=0)
    s = sub.add_parser("check"); s.add_argument("folder"); s.add_argument("--lineage", required=True); s.add_argument("--src"); s.add_argument("--min-dist", type=float, default=0.7)
    s = sub.add_parser("audit"); s.add_argument("--train", required=True); s.add_argument("--test", required=True); s.add_argument("--lineage")
    a = ap.parse_args()
    if a.cmd == "augment": o = augment(a.src, a.out, [x.strip() for x in a.ops.split(",") if x.strip()], a.n, a.sigma, a.seed, a.frac)
    elif a.cmd == "check": o = check(a.folder, a.lineage, a.src, a.min_dist)
    else: o = audit(a.train, a.test, a.lineage)
    print(json.dumps(o, indent=1))


def _columns_hint():
    """name the columns of any CSV given on the command line, so a wrong column name is easy to fix"""
    try:
        import os
        return "".join(f"\n  {a} has the columns: " + ", ".join(h.strip() for h in open(a).readline().strip().replace("\t", ",").split(",")) for a in sys.argv[1:] if a.lower().endswith((".csv", ".tsv")) and os.path.isfile(a))
    except Exception: return ""


if __name__ == "__main__":
    try: main()
    except ImportError as e: sys.exit(f"error: this command needs the package {e.name or e}: pip install {(e.name or str(e)).replace('_', '-')}")
    except (ValueError, OSError) as e: sys.exit(f"error: {e}" + (_columns_hint() if "column" in str(e) else ""))
    except KeyError as e: sys.exit(f"error: missing column, key or name {e} in the input{_columns_hint()}\n  if your column has another name, pass it with the skill's column flag (see --help)")
    except (IndexError, StopIteration, EOFError) as e: sys.exit(f"error: input is empty or malformed ({type(e).__name__}{': ' + str(e) if str(e) else ''})")
    except Exception as e:
        if type(e).__name__ in ("UnknownFileTypeError", "BadZipFile", "UnpicklingError"): sys.exit(f"error: cannot read the input file ({type(e).__name__}: {e})")
        raise
