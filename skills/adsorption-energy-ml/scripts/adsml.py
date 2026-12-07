#!/usr/bin/env python3
"""Adsorption-energy learning: CatBERTa-style text, OC20-style out-of-distribution splits, explainable features, baselines and the energy-difference check.

  text        python adsml.py text adslab.cif --adsorbate-atoms 2 --bulk Pt3Ni --miller 1 1 1     one text string from a relaxed or initial structure (needs ase)
  text-table  python adsml.py text-table systems.csv --out texts.csv                                strings from columns adsorbate, bulk, miller, connections
  split       python adsml.py split systems.csv --by both --test-frac 0.2 --seed 0 --out split.csv  train / id / ood_ads / ood_cat / ood_both with a leakage report
  featurize   python adsml.py featurize systems.csv --out feats.csv                                  physically named features of the site, bulk and adsorbate
  cv          python adsml.py cv systems.csv --target energy --group bulk --model all              grouped k-fold: mean, ridge, k-NN; MAE, RMSE, EwT
  importance  python adsml.py importance systems.csv --target energy --group bulk                  permutation importance of the ridge model on held-out folds
  delta       python adsml.py delta preds.csv --true energy --pred pred --key system               error on energy differences within a system against error on energies

Input columns: adsorbate (e.g. *CO, *OH, *CH2OH), bulk (formula, e.g. Pt3Ni), miller ("1 1 1" or 111), site (binding-site surface elements, e.g. "Pt Pt Ni"),
optional connections ("C:Pt,Pt;O:" lists each adsorbate atom's surface neighbours), and a target column in eV.
`text`, `text-table` and `split` use the standard library (`text` needs ase); the rest need numpy.
"""
import argparse, csv, json, math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EL = json.load(open(os.path.join(HERE, "..", "references", "elements.json")))
PROPS = ["X", "r_atomic", "group", "row", "vec", "Z"]
SEP = "</s>"   # RoBERTa separator, as in CatBERTa's inputs


def formula(text):
    s = text.strip().lstrip("*").replace(" ", "")
    if not s: raise ValueError("empty formula")
    out = {}; pos = 0
    for m in re.finditer(r"([A-Z][a-z]?)(\d*\.?\d*)", s):
        if m.start() != pos: raise ValueError(f"cannot read '{text}' at '{s[pos:]}'")
        el, n = m.group(1), m.group(2)
        if el not in EL: raise ValueError(f"unknown element '{el}' in '{text}'")
        out[el] = out.get(el, 0.0) + (float(n) if n else 1.0); pos = m.end()
    if pos != len(s): raise ValueError(f"cannot read '{text}' at '{s[pos:]}'")
    return out


def miller(m):
    m = str(m).strip().strip("()[]").replace(",", " ")
    parts = m.split() if " " in m else re.findall(r"-?\d", m)
    try: v = [int(x) for x in parts]
    except ValueError: raise ValueError(f"cannot read Miller index '{m}'")
    if len(v) != 3: raise ValueError(f"Miller index needs three integers, got '{m}'")
    return v


def text_string(adsorbate, bulk, mil, connections=""):
    """Three sections as in CatBERTa (adsorbate </s> bulk and facet </s> adsorbate atoms with neighbours), first shell only; CatBERTa's released str4 text adds site type and second shell."""
    formula(adsorbate); formula(bulk); h = miller(mil)
    conf = []
    for part in [p for p in str(connections or "").split(";") if p.strip()]:
        a, _, nb = part.partition(":"); nb = [x.strip() for x in nb.split(",") if x.strip()]
        conf.append(f"{a.strip()} [{' '.join(sorted(nb))}]" if nb else f"{a.strip()} []")
    return f"{adsorbate.strip()}{SEP}{bulk.strip()} ({' '.join(map(str, h))}){SEP}{' '.join(conf) if conf else 'no configuration'}"


def text_from_structure(path, n_ads, bulk, mil, mult=1.25):
    try:
        from ase.io import read
        from ase.data import covalent_radii
    except ImportError: raise ValueError("text from a structure needs ase: pip install ase")
    a = read(path); n = len(a)
    if not 0 < n_ads < n: raise ValueError("--adsorbate-atoms must be between 1 and the number of atoms - 1 (adsorbate atoms are the last ones, as in OC20 and catalyst-adsorption)")
    ads = sorted(range(n - n_ads, n), key=lambda i: a.positions[i, 2]); surf = list(range(n - n_ads)); sym = a.get_chemical_symbols(); conn = []
    for i in ads:
        d = a.get_distances(i, surf, mic=True)
        nb = [sym[j] for j, dist in zip(surf, d) if dist <= mult * (covalent_radii[a.numbers[i]] + covalent_radii[a.numbers[j]])]
        conn.append(f"{sym[i]}:{','.join(nb)}")
    ads_formula = "*" + "".join(f"{e}{c if c > 1 else ''}" for e, c in _counts([sym[i] for i in ads]))   # adsorbate atoms listed lowest (binding) first
    return {"text": text_string(ads_formula, bulk, mil, ";".join(conn)), "adsorbate": ads_formula, "connections": ";".join(conn), "cutoff": f"{mult} x sum of covalent radii"}


def _counts(syms):
    order = [e for e in ("C", "H", "O", "N", "S") if e in syms] + sorted(set(syms) - {"C", "H", "O", "N", "S"})
    return [(e, syms.count(e)) for e in order]


def rows_of(path):
    rows = list(csv.DictReader(open(path)))
    if not rows: raise ValueError("empty CSV")
    return rows


def split(rows, by="both", frac=0.2, seed=0):
    """OC20-style: hold out a fraction of adsorbates and/or bulks; rows touching neither are train or in-distribution test."""
    if by not in ("adsorbate", "bulk", "both", "random"): raise ValueError("--by is adsorbate, bulk, both or random")
    rng = random.Random(seed)
    ads = sorted({r["adsorbate"] for r in rows}); bulks = sorted({r["bulk"] for r in rows})
    hold_a = set(rng.sample(ads, max(1, round(frac * len(ads))))) if by in ("adsorbate", "both") and len(ads) > 1 else set()
    hold_b = set(rng.sample(bulks, max(1, round(frac * len(bulks))))) if by in ("bulk", "both") and len(bulks) > 1 else set()
    out = []
    for r in rows:
        a, b = r["adsorbate"] in hold_a, r["bulk"] in hold_b
        lab = "ood_both" if a and b else "ood_ads" if a else "ood_cat" if b else ("id" if rng.random() < frac else "train")
        out.append({**r, "split": lab})
    train = [r for r in out if r["split"] == "train"]; ta, tb = {r["adsorbate"] for r in train}, {r["bulk"] for r in train}
    rep = {}
    for lab in ("id", "ood_ads", "ood_cat", "ood_both"):
        t = [r for r in out if r["split"] == lab]
        rep[lab] = {"n": len(t), "adsorbates_seen_in_train": sum(r["adsorbate"] in ta for r in t), "bulks_seen_in_train": sum(r["bulk"] in tb for r in t)}
    leak = (rep["ood_ads"]["adsorbates_seen_in_train"] + rep["ood_both"]["adsorbates_seen_in_train"] + rep["ood_cat"]["bulks_seen_in_train"] + rep["ood_both"]["bulks_seen_in_train"])
    return out, {"by": by, "n_train": len(train), "splits": rep, "held_out_adsorbates": sorted(hold_a), "held_out_bulks": sorted(hold_b), "leakage_rows": leak,
                 "note": "report every OOD split separately; an ID-only number overstates how a model transfers to new surfaces"}


def features(r):
    f = {}
    site = [s for s in re.split(r"[\s,;]+", r.get("site", "") or "") if s]
    for s in site:
        if s not in EL: raise ValueError(f"unknown site element '{s}'")
    f["site_coordination"] = len(site)
    for p in PROPS:
        v = [EL[s][p] for s in site if EL[s].get(p) is not None]
        f[f"site_mean_{p}"] = sum(v) / len(v) if v else float("nan"); f[f"site_range_{p}"] = (max(v) - min(v)) if v else float("nan")
    comp = formula(r["bulk"]); tot = sum(comp.values())
    for p in ("X", "vec", "group", "r_atomic"):
        v = [(EL[e][p], c) for e, c in comp.items() if EL[e].get(p) is not None]
        f[f"bulk_mean_{p}"] = sum(x * c for x, c in v) / sum(c for _, c in v) if v else float("nan")
    f["bulk_n_elements"] = len(comp)
    h = [abs(x) for x in miller(r.get("miller", "111"))]; f["miller_sum"] = sum(h); f["miller_max"] = max(h)
    ad = formula(r["adsorbate"])
    for e in ("C", "H", "O", "N"): f[f"ads_n_{e}"] = ad.get(e, 0.0)
    f["ads_n_atoms"] = sum(ad.values())
    first = re.match(r"\*?([A-Z][a-z]?)", r["adsorbate"].strip()).group(1)       # binding atom written first after '*', as in OC20 names
    f["ads_binding_X"] = EL[first]["X"]; f["ads_binding_valence"] = {"H": 1, "O": 2, "N": 3, "C": 4, "S": 2}.get(first, 0)
    return f


def matrix(rows, target=None):
    import numpy as np
    F = [features(r) for r in rows]; names = list(F[0])
    X = np.array([[f[n] for n in names] for f in F], float)
    col_mean = np.nanmean(X, 0); col_mean = np.where(np.isnan(col_mean), 0, col_mean); idx = np.where(np.isnan(X)); X[idx] = col_mean[idx[1]]
    y = None
    if target:
        try: y = np.array([float(r[target]) for r in rows])
        except (KeyError, ValueError): raise ValueError(f"target column '{target}' missing or not numeric")
    return X, y, names


def fit_predict(model, Xtr, ytr, Xte, alpha=1.0, k=5):
    import numpy as np
    if model == "mean": return np.full(len(Xte), ytr.mean())
    mu, sd = Xtr.mean(0), Xtr.std(0); sd[sd == 0] = 1; A, B = (Xtr - mu) / sd, (Xte - mu) / sd
    if model == "ridge":
        with np.errstate(all="ignore"):   # numpy 2.0 with Apple Accelerate warns spuriously inside matmul; results are checked by the tests
            w = np.linalg.solve(A.T @ A + alpha * np.eye(A.shape[1]), A.T @ (ytr - ytr.mean())); return B @ w + ytr.mean()
    if model == "knn":
        d = ((B[:, None, :] - A[None, :, :]) ** 2).sum(-1); nn = np.argsort(d, 1)[:, :min(k, len(A))]; return ytr[nn].mean(1)
    raise ValueError(f"unknown model '{model}'")


def folds(rows, group, n, seed=0):
    keys = [r[group] if group != "none" else str(i) for i, r in enumerate(rows)]
    uniq = sorted(set(keys)); random.Random(seed).shuffle(uniq)
    if len(uniq) < n: raise ValueError(f"only {len(uniq)} distinct '{group}' values; use fewer folds")
    fold_of = {u: i % n for i, u in enumerate(uniq)}
    return [fold_of[k] for k in keys]


def metrics(y, p):
    import numpy as np
    e = np.abs(y - p)
    return {"mae": round(float(e.mean()), 4), "rmse": round(float(np.sqrt((e ** 2).mean())), 4), "ewt_0.02": round(float((e < 0.02).mean()), 4), "within_0.1": round(float((e < 0.1).mean()), 4)}


def cv(rows, target, group="bulk", n=5, models=("mean", "ridge", "knn"), seed=0):
    import numpy as np
    X, y, names = matrix(rows, target); fo = np.array(folds(rows, group, n, seed)); out = {}
    for m in models:
        p = np.zeros(len(y))
        for k in range(n):
            te = fo == k; p[te] = fit_predict(m, X[~te], y[~te], X[te])
        out[m] = metrics(y, p)
    best = min((m for m in out if m != "mean"), key=lambda m: out[m]["mae"], default=None)
    return {"target": target, "group": group, "folds": n, "n": len(y), "n_features": len(names), "cv": out,
            "beats_mean": bool(best and out[best]["mae"] < out["mean"]["mae"]), "best": best,
            "note": "grouped folds keep every row of a held-out group out of training; EwT_0.02 is the OC20 'energy within threshold' (|error| < 0.02 eV)"}


def importance(rows, target, group="bulk", n=5, repeats=5, seed=0):
    import numpy as np
    X, y, names = matrix(rows, target); fo = np.array(folds(rows, group, n, seed)); rng = np.random.default_rng(seed); drop = np.zeros(len(names)); base_all = []
    for k in range(n):
        te = fo == k; base = np.abs(fit_predict("ridge", X[~te], y[~te], X[te]) - y[te]).mean(); base_all.append(base)
        for j in range(len(names)):
            s = 0.0
            for _ in range(repeats):
                Xp = X[te].copy(); Xp[:, j] = rng.permutation(Xp[:, j]); s += np.abs(fit_predict("ridge", X[~te], y[~te], Xp) - y[te]).mean()
            drop[j] += s / repeats - base
    drop /= n; order = np.argsort(-drop)
    return {"target": target, "group": group, "model": "ridge on standardized features", "baseline_mae": round(float(np.mean(base_all)), 4),
            "importance_mae_increase": [{"feature": names[i], "delta_mae": round(float(drop[i]), 4)} for i in order if abs(drop[i]) > 1e-9][:15],
            "note": "importance is measured on held-out folds; correlated features share credit, so read groups (site, bulk, adsorbate) rather than single columns"}


def delta(rows, t, p, key):
    import numpy as np
    by = {}
    for r in rows: by.setdefault(r[key], []).append((float(r[t]), float(r[p])))
    de, agree, ab = [], [], []
    for v in by.values():
        ab += [abs(a - b) for a, b in v]
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                dt, dp = v[i][0] - v[j][0], v[i][1] - v[j][1]; de.append(abs(dt - dp))
                if abs(dt) > 1e-9: agree.append(math.copysign(1, dt) == math.copysign(1, dp))
    if not de: raise ValueError(f"no key in '{key}' has two or more rows; nothing to difference")
    mae, dmae = float(np.mean(ab)), float(np.mean(de))
    return {"n_rows": len(ab), "n_pairs": len(de), "mae_energy": round(mae, 4), "mae_energy_difference": round(dmae, 4), "ordering_accuracy": round(float(np.mean(agree)), 4) if agree else None,
            "error_cancellation": dmae < mae * math.sqrt(2), "note": "independent errors would give a difference MAE near sqrt(2) x the energy MAE; less means systematic errors cancel within a system (CatBERTa's observation)"}


def wcsv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n"); w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("text"); s.add_argument("cif"); s.add_argument("--adsorbate-atoms", type=int, required=True); s.add_argument("--bulk", required=True); s.add_argument("--miller", nargs=3, default=["1", "1", "1"]); s.add_argument("--mult", type=float, default=1.25)
    s = sub.add_parser("text-table"); s.add_argument("csv"); s.add_argument("--out", required=True)
    s = sub.add_parser("split"); s.add_argument("csv"); s.add_argument("--by", default="both"); s.add_argument("--test-frac", type=float, default=0.2); s.add_argument("--seed", type=int, default=0); s.add_argument("--out", required=True)
    s = sub.add_parser("featurize"); s.add_argument("csv"); s.add_argument("--out", required=True)
    for n in ("cv", "importance"):
        s = sub.add_parser(n); s.add_argument("csv"); s.add_argument("--target", required=True); s.add_argument("--group", default="bulk"); s.add_argument("--folds", type=int, default=5); s.add_argument("--seed", type=int, default=0)
        if n == "cv": s.add_argument("--model", default="all")
    s = sub.add_parser("delta"); s.add_argument("csv"); s.add_argument("--true", required=True); s.add_argument("--pred", required=True); s.add_argument("--key", required=True)
    a = ap.parse_args()
    if a.cmd == "text": o = text_from_structure(a.cif, a.adsorbate_atoms, a.bulk, " ".join(a.miller), a.mult)
    elif a.cmd == "text-table":
        rows = rows_of(a.csv); out = []; bad = 0
        for r in rows:
            try: out.append({**r, "text": text_string(r["adsorbate"], r["bulk"], r.get("miller", "111"), r.get("connections", "")), "valid": 1})
            except (ValueError, KeyError): out.append({**r, "text": "", "valid": 0}); bad += 1
        wcsv(a.out, out); o = {"rows": len(out), "invalid": bad, "out": a.out, "example": next((r["text"] for r in out if r["valid"]), None)}
    elif a.cmd == "split":
        out, o = split(rows_of(a.csv), a.by, a.test_frac, a.seed); wcsv(a.out, out); o["out"] = a.out
    elif a.cmd == "featurize":
        rows = rows_of(a.csv); wcsv(a.out, [{**r, **{k: round(v, 5) for k, v in features(r).items()}} for r in rows]); o = {"rows": len(rows), "features": len(features(rows[0])), "out": a.out}
    elif a.cmd == "cv": o = cv(rows_of(a.csv), a.target, a.group, a.folds, ("mean", "ridge", "knn") if a.model == "all" else ("mean", a.model), a.seed)
    elif a.cmd == "importance": o = importance(rows_of(a.csv), a.target, a.group, a.folds, seed=a.seed)
    else: o = delta(rows_of(a.csv), a.true, a.pred, a.key)
    print(json.dumps(o, indent=1))


def _columns_hint():
    """name the columns of any CSV given on the command line, so a wrong column name is easy to fix"""
    try:
        import os
        return "".join(f"\n  {a} has the columns: " + ", ".join(h.strip() for h in open(a).readline().strip().replace("\t", ",").split(",")) for a in sys.argv[1:] if a.lower().endswith((".csv", ".tsv")) and os.path.isfile(a))
    except Exception: return ""


if __name__ == "__main__":
    try: main()
    except ImportError as e: sys.exit(f"error: {e}; this command needs numpy (pip install numpy)")
    except (ValueError, OSError) as e: sys.exit(f"error: {e}" + (_columns_hint() if "column" in str(e) else ""))
    except KeyError as e: sys.exit(f"error: missing column, key or name {e} in the input{_columns_hint()}\n  if your column has another name, pass it with the skill's column flag (see --help)")
    except (IndexError, StopIteration, EOFError) as e: sys.exit(f"error: input is empty or malformed ({type(e).__name__}{': ' + str(e) if str(e) else ''})")
    except Exception as e:
        if type(e).__name__ in ("UnknownFileTypeError", "BadZipFile", "UnpicklingError"): sys.exit(f"error: cannot read the input file ({type(e).__name__}: {e})")
        raise
