#!/usr/bin/env python3
"""CO2 absorption in ionic liquids: ion parsing and charge balance, solubility units, ion-grouped splits, fingerprint baselines and fragment-level explanations.

  parse      python ilco2.py parse "CCCCn1cc[n+](C)c1.F[B-](F)(F)F"          cation and anion, formal charges, neutrality, molar mass
  units      python ilco2.py units --x 0.35 --il "CCCCn1cc[n+](C)c1.F[B-](F)(F)F"   mole fraction <-> molality (mol CO2 / kg IL)
  split      python ilco2.py split data.csv --smiles smiles --by il|cation|anion --k 5 --out folds.csv   folds grouped by ionic liquid or by ion, with leakage counts
  baseline   python ilco2.py baseline data.csv --smiles smiles --target x_co2 --t T --p P --by il   mean, ridge and k-NN on cation + anion fingerprints, T and P
  fragments  python ilco2.py fragments data.csv --smiles smiles --target x_co2                   functional groups present and the mean target with and without each

Data: one row per measurement (an IL at a temperature T in K and pressure P in bar). RDKit; numpy for baselines.
"""
import argparse, csv, json, math, random, statistics as st, sys

GROUPS = {"imidazolium": "c1c[n+]cn1", "pyridinium": "c1cc[n+]cc1", "ammonium": "[NX4+]", "phosphonium": "[PX4+]", "pyrrolidinium": "[N+]1CCCC1",
          "amine (neutral N-H)": "[NX3;H2,H1;!$(NC=O)]", "carboxylate": "C(=O)[O-]", "acetate": "CC(=O)[O-]", "fluoroalkyl CF3": "C(F)(F)F", "sulfonyl": "S(=O)(=O)",
          "bis(triflyl)imide": "[N-](S(=O)(=O)C(F)(F)F)S(=O)(=O)C(F)(F)F", "tetrafluoroborate": "F[B-](F)(F)F", "hexafluorophosphate": "F[P-](F)(F)(F)(F)F",
          "ether": "[OD2]([#6])[#6]", "hydroxyl": "[OX2H]", "long alkyl (>= C6)": "CCCCCC"}


def chem():
    try:
        from rdkit import Chem, RDLogger; RDLogger.DisableLog("rdApp.*"); return Chem
    except ImportError: raise ValueError("RDKit is required: pip install rdkit")


def parse(smiles):
    Chem = chem(); from rdkit.Chem import Descriptors
    frags = smiles.split(".")
    mols = [Chem.MolFromSmiles(f) for f in frags]
    if any(m is None for m in mols): raise ValueError(f"invalid SMILES '{smiles}'")
    ch = [Chem.GetFormalCharge(m) for m in mols]
    cat = [Chem.MolToSmiles(m) for m, c in zip(mols, ch) if c > 0]; an = [Chem.MolToSmiles(m) for m, c in zip(mols, ch) if c < 0]
    if not cat or not an: raise ValueError("an ionic liquid needs at least one cation and one anion fragment")
    return {"cation": ".".join(sorted(cat)), "anion": ".".join(sorted(an)), "charges": ch, "net_charge": sum(ch), "neutral": sum(ch) == 0,
            "molar_mass_g_mol": round(sum(Descriptors.MolWt(m) for m in mols), 3), "canonical": ".".join(sorted(Chem.MolToSmiles(m) for m in mols))}


def units(x=None, m=None, il=None, mass=None):
    M = mass or parse(il)["molar_mass_g_mol"]
    if x is not None:
        if not 0 <= x < 1: raise ValueError("mole fraction must be in [0, 1)")
        return {"x_co2": x, "molality_mol_kg": round(x / (1 - x) / (M / 1000), 5), "il_molar_mass": M}
    if m is None: raise ValueError("give --x or --molality")
    r = m * M / 1000; return {"molality_mol_kg": m, "x_co2": round(r / (1 + r), 6), "il_molar_mass": M}


def rows_of(path, col):
    r = list(csv.DictReader(open(path)))
    if not r or col not in r[0]: raise ValueError(f"column '{col}' missing in {path}")
    return r


def keys(rows, col, by):
    p = {s: parse(s) for s in {r[col] for r in rows}}
    k = {"il": "canonical", "cation": "cation", "anion": "anion"}.get(by)
    if not k: raise ValueError("--by is il, cation or anion")
    return [p[r[col]][k] for r in rows], p


def folds(rows, col, by, k, seed=0):
    g, p = keys(rows, col, by); u = sorted(set(g)); random.Random(seed).shuffle(u)
    if len(u) < k: raise ValueError(f"only {len(u)} distinct groups for {k} folds")
    f = {x: i % k for i, x in enumerate(u)}; return [f[x] for x in g], p


def split(rows, col, by="il", k=5, seed=0):
    fo, p = folds(rows, col, by, k, seed); out = [{**r, "fold": f} for r, f in zip(rows, fo)]; rep = {}
    for name in ("il", "cation", "anion"):
        kk = {"il": "canonical", "cation": "cation", "anion": "anion"}[name]; leak = 0
        for f in range(k):
            tr = {p[r[col]][kk] for r in out if r["fold"] != f}; leak += sum(p[r[col]][kk] in tr for r in out if r["fold"] == f)
        rep[f"test_rows_sharing_{name}_with_train"] = leak
    return out, {"by": by, "k": k, "rows": len(rows), "fold_sizes": [fo.count(i) for i in range(k)], **rep,
                 "note": "grouping by IL still shares ions across folds; group by cation or anion to test new ions"}


def fps(rows, col, extra):
    import numpy as np
    Chem = chem(); from rdkit.Chem import rdFingerprintGenerator
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=512); cache = {}; X = []
    for r in rows:
        s = r[col]
        if s not in cache:
            p = parse(s); cache[s] = np.concatenate([np.array(gen.GetCountFingerprintAsNumPy(Chem.MolFromSmiles(p[w])), float) for w in ("cation", "anion")])
        X.append(np.concatenate([cache[s], [float(r[e]) for e in extra]]))
    return np.array(X)


def baseline(rows, col, target, extra=(), by="il", k=5, seed=0):
    import numpy as np
    X = fps(rows, col, extra); y = np.array([float(r[target]) for r in rows]); fo = np.array(folds(rows, col, by, k, seed)[0]); res = {}
    for m in ("mean", "ridge", "knn"):
        p = np.zeros(len(y))
        for f in range(k):
            te = fo == f; Xtr, ytr, Xte = X[~te], y[~te], X[te]
            if m == "mean": p[te] = ytr.mean(); continue
            mu, sd = Xtr.mean(0), Xtr.std(0); sd[sd == 0] = 1; A, B = (Xtr - mu) / sd, (Xte - mu) / sd
            with np.errstate(all="ignore"):
                if m == "ridge": p[te] = B @ np.linalg.solve(A.T @ A + 10 * np.eye(A.shape[1]), A.T @ (ytr - ytr.mean())) + ytr.mean()
                else: d = ((B[:, None] - A[None]) ** 2).sum(-1); p[te] = ytr[np.argsort(d, 1)[:, :5]].mean(1)
        ss = ((y - y.mean()) ** 2).sum(); res[m] = {"mae": round(float(np.abs(p - y).mean()), 5), "r2": round(float(1 - ((p - y) ** 2).sum() / ss), 4) if ss else None}
    best = min(("ridge", "knn"), key=lambda m: res[m]["mae"])
    return {"target": target, "rows": len(y), "grouping": by, "folds": k, "features": f"Morgan counts (cation 512 + anion 512) + {', '.join(extra) or 'none'}", "cv": res, "best": best,
            "beats_mean": res[best]["mae"] < res["mean"]["mae"], "note": "the paper reports MAE 0.0137 and R2 0.9884 on its own split; compare on the same grouping, since random row splits share ILs"}


def fragments(rows, col, target):
    Chem = chem(); pats = {k: Chem.MolFromSmarts(v) for k, v in GROUPS.items()}; has = {}
    for s in {r[col] for r in rows}:
        m = Chem.MolFromSmiles(s); has[s] = {k: m.HasSubstructMatch(p) for k, p in pats.items()}
    out = []
    for g in GROUPS:
        a = [float(r[target]) for r in rows if has[r[col]][g]]; b = [float(r[target]) for r in rows if not has[r[col]][g]]
        if a and b: out.append({"group": g, "rows_with": len(a), "ils_with": sum(v[g] for v in has.values()), "mean_with": round(st.fmean(a), 4), "mean_without": round(st.fmean(b), 4), "difference": round(st.fmean(a) - st.fmean(b), 4)})
    out.sort(key=lambda x: -abs(x["difference"]))
    return {"target": target, "groups": out, "note": "marginal differences are confounded by T, P and co-occurring groups; compare at matched T and P, and use them as hypotheses (e.g. amine and carboxylate groups that bind CO2 chemically)"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("parse").add_argument("smiles")
    s = sub.add_parser("units"); s.add_argument("--x", type=float); s.add_argument("--molality", type=float); s.add_argument("--il"); s.add_argument("--mass", type=float)
    s = sub.add_parser("split"); s.add_argument("csv"); s.add_argument("--smiles", default="smiles"); s.add_argument("--by", default="il"); s.add_argument("--k", type=int, default=5); s.add_argument("--out", required=True)
    s = sub.add_parser("baseline"); s.add_argument("csv"); s.add_argument("--smiles", default="smiles"); s.add_argument("--target", required=True); s.add_argument("--t"); s.add_argument("--p"); s.add_argument("--by", default="il"); s.add_argument("--k", type=int, default=5)
    s = sub.add_parser("fragments"); s.add_argument("csv"); s.add_argument("--smiles", default="smiles"); s.add_argument("--target", required=True)
    a = ap.parse_args()
    if a.cmd == "parse": o = parse(a.smiles)
    elif a.cmd == "units":
        if not (a.il or a.mass): raise ValueError("give --il SMILES or --mass")
        o = units(a.x, a.molality, a.il, a.mass)
    elif a.cmd == "split":
        out, o = split(rows_of(a.csv, a.smiles), a.smiles, a.by, a.k)
        with open(a.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
        o["out"] = a.out
    elif a.cmd == "baseline": o = baseline(rows_of(a.csv, a.smiles), a.smiles, a.target, [c for c in (a.t, a.p) if c], a.by, a.k)
    else: o = fragments(rows_of(a.csv, a.smiles), a.smiles, a.target)
    print(json.dumps(o, indent=1))


def _columns_hint():
    """name the columns of any CSV given on the command line, so a wrong column name is easy to fix"""
    try:
        import os
        return "".join(f"\n  {a} has the columns: " + ", ".join(h.strip() for h in open(a).readline().strip().replace("\t", ",").split(",")) for a in sys.argv[1:] if a.lower().endswith((".csv", ".tsv")) and os.path.isfile(a))
    except Exception: return ""


if __name__ == "__main__":
    try: main()
    except ImportError as e: sys.exit(f"error: {e}; baselines need numpy")
    except (ValueError, OSError) as e: sys.exit(f"error: {e}" + (_columns_hint() if "column" in str(e) else ""))
    except KeyError as e: sys.exit(f"error: missing column, key or name {e} in the input{_columns_hint()}\n  if your column has another name, pass it with the skill's column flag (see --help)")
    except (IndexError, StopIteration, EOFError) as e: sys.exit(f"error: input is empty or malformed ({type(e).__name__}{': ' + str(e) if str(e) else ''})")
    except Exception as e:
        if type(e).__name__ in ("UnknownFileTypeError", "BadZipFile", "UnpicklingError"): sys.exit(f"error: cannot read the input file ({type(e).__name__}: {e})")
        raise
