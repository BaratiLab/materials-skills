#!/usr/bin/env python3
"""Composition-based property baselines with honest splits (numpy; scikit-learn optional for rf/gbm).

  featurize  python matml.py featurize data.csv --col composition --out feats.csv            Magpie-style features (115 columns)
  split      python matml.py split data.csv --col composition --group chemsys --out splits/  train/valid/test with a leakage report
  leakage    python matml.py leakage train.csv test.csv --col composition                    shared formulas and chemical systems
  evaluate   python matml.py evaluate train.csv test.csv --col composition --target y --model rf [--out pred.csv]
  cv         python matml.py cv data.csv --col composition --target y --model rf --folds 5 [--group chemsys]
  predict    python matml.py predict train.csv queries.csv --col composition --target y --model rf --out pred.csv [--exclude-self]

Models: mean (the dummy baseline), knn, ridge (numpy), rf and gbm (scikit-learn). `evaluate` and `cv` always report the mean baseline and k-NN next to the
chosen model, because a model that cannot beat them has learned nothing. Compositions are formula strings such as Fe2O3 or Fe0.62C0.001.
"""
import argparse, csv, json, math, os, re, sys
try:
    import numpy as np
except ImportError:   # --help works without numpy; every command reports the missing package
    np = None

HERE = os.path.dirname(os.path.abspath(__file__))
EL = json.load(open(os.path.join(HERE, "..", "references", "elements.json")))
SYMS = sorted(EL, key=lambda s: EL[s]["Z"])
PROPS = ["Z", "mass", "X", "r_atomic", "r_metallic", "group", "row", "vec", "melting_K", "density_g_cm3"]
STATS = ["mean", "range", "mad", "min", "max"]


def parse_formula(text):
    s = text.strip().replace(" ", ""); pos = 0
    if not s: raise ValueError("empty composition")
    def num():
        nonlocal pos
        m = re.match(r"\d*\.?\d+(?:[eE][-+]?\d+)?", s[pos:])
        if not m: return 1.0
        pos += len(m.group(0)); return float(m.group(0))
    def grp():
        nonlocal pos
        out = {}
        while pos < len(s):
            c = s[pos]
            if c in "([":
                pos += 1; inner = grp()
                if pos >= len(s) or s[pos] not in ")]": raise ValueError(f"unbalanced bracket in '{text}'")
                pos += 1; n = num()
                for k, v in inner.items(): out[k] = out.get(k, 0) + v * n
            elif c in ")]": return out
            else:
                m = re.match(r"[A-Z][a-z]?", s[pos:])
                if not m or m.group(0) not in EL: raise ValueError(f"cannot read an element at '{s[pos:pos + 3]}' in '{text}'")
                pos += len(m.group(0)); out[m.group(0)] = out.get(m.group(0), 0) + num()
        return out
    comp = grp()
    if pos != len(s) or not comp: raise ValueError(f"cannot parse composition '{text}'")
    return comp


def prop(e, p):
    v = EL[e][p]
    if v is None and p == "r_metallic": v = EL[e]["r_atomic"]
    return v


def fractions(comp):
    t = sum(comp.values())
    if t <= 0: raise ValueError("composition has no atoms")
    return {e: v / t for e, v in comp.items()}


def feature_names():
    n = [f"{p}_{s}" for p in PROPS for s in STATS]
    return n + ["n_elements", "p2_norm", "p3_norm", "p5_norm", "max_ionic_character", "mean_ionic_character"] + [f"frac_{s}" for s in SYMS]


def features(comp):
    f = fractions(comp); els = list(f); w = np.array([f[e] for e in els]); out = []
    for p in PROPS:
        vals = [prop(e, p) for e in els]
        if any(v is None for v in vals): out += [float("nan")] * len(STATS); continue
        v = np.array(vals, float); mean = float(w @ v)
        out += [mean, float(v.max() - v.min()), float(w @ np.abs(v - mean)), float(v.min()), float(v.max())]
    out += [len(els)] + [float((w ** q).sum() ** (1 / q)) for q in (2, 3, 5)]
    ion = [1 - math.exp(-0.25 * (EL[a]["X"] - EL[b]["X"]) ** 2) for i, a in enumerate(els) for b in els[i + 1:] if EL[a]["X"] is not None and EL[b]["X"] is not None]
    out += [max(ion) if ion else 0.0, float(sum(w[i] * w[j] * (1 - math.exp(-0.25 * (EL[a]["X"] - EL[b]["X"]) ** 2)) for i, a in enumerate(els) for j, b in enumerate(els) if i < j and EL[a]["X"] is not None and EL[b]["X"] is not None) * 2) if len(els) > 1 else 0.0]
    out += [f.get(s, 0.0) for s in SYMS]
    return out


def read_rows(path):
    with open(path, newline="") as fh: return list(csv.DictReader(fh))


def matrix(rows, col):
    X, bad = [], 0
    for r in rows:
        try: X.append(features(parse_formula(r[col])))
        except (ValueError, KeyError): X.append(None); bad += 1
    if bad == len(rows): raise ValueError(f"no row of column '{col}' is a readable composition")
    return X, bad


def chemsys(text): return "-".join(sorted(parse_formula(text)))
def reduced_key(text):
    c = parse_formula(text); t = sum(c.values()); return tuple(sorted((e, round(v / t, 4)) for e, v in c.items()))


# ---------------------------------------------------------------- models
class Model:
    def __init__(self, kind, seed=0, k=5):
        self.kind, self.seed, self.k = kind, seed, k

    def fit(self, X, y):
        X = np.array(X, float); y = np.array(y, float)
        self.med = np.nanmedian(X, axis=0); self.med[np.isnan(self.med)] = 0.0
        X = np.where(np.isnan(X), self.med, X)
        keep = X.std(axis=0) > 1e-12; self.keep = keep
        X = X[:, keep]; self.mu = X.mean(axis=0); self.sd = X.std(axis=0); Z = (X - self.mu) / self.sd
        self.y, self.ymean = y, float(y.mean())
        if self.kind == "mean": pass
        elif self.kind == "knn": self.Z = Z
        elif self.kind == "ridge":
            A = np.c_[Z, np.ones(len(Z))]; reg = np.eye(A.shape[1]) * 1.0; reg[-1, -1] = 0
            self.w = np.linalg.solve(A.T @ A + reg, A.T @ y)
        elif self.kind in ("rf", "gbm"):
            try: from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
            except ImportError: raise ValueError("scikit-learn is required for rf/gbm: pip install scikit-learn")
            self.m = (RandomForestRegressor(n_estimators=300, random_state=self.seed, n_jobs=-1, min_samples_leaf=1, max_features=0.33) if self.kind == "rf"
                      else GradientBoostingRegressor(n_estimators=400, max_depth=4, learning_rate=0.05, subsample=0.8, random_state=self.seed))
            self.m.fit(X, y)
        else: raise ValueError(f"unknown model '{self.kind}' (mean, knn, ridge, rf, gbm)")
        return self

    def predict(self, X, exclude_self=False):
        X = np.array(X, float); X = np.where(np.isnan(X), self.med, X)[:, self.keep]
        if self.kind == "mean": return np.full(len(X), self.ymean), np.full(len(X), float(self.y.std()))
        Z = (X - self.mu) / self.sd
        if self.kind == "knn":
            D = ((Z[:, None, :] - self.Z[None, :, :]) ** 2).sum(-1) ** 0.5
            if exclude_self: D[D < 1e-9] = np.inf
            idx = np.argsort(D, axis=1)[:, :self.k]; vals = self.y[idx]
            wts = 1.0 / (np.take_along_axis(D, idx, axis=1) + 1e-6); mu = (vals * wts).sum(1) / wts.sum(1)
            return mu, vals.std(1)
        if self.kind == "ridge": return np.c_[Z, np.ones(len(Z))] @ self.w, np.full(len(X), float("nan"))
        trees = np.array([t.predict(X) for t in self.m.estimators_]) if self.kind == "rf" else None
        if self.kind == "rf": return trees.mean(0), trees.std(0)
        return self.m.predict(X), np.full(len(X), float("nan"))


def rank(a):
    a = np.asarray(a, float); o = np.argsort(a); r = np.empty(len(a)); i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and a[o[j + 1]] == a[o[i]]: j += 1
        r[o[i:j + 1]] = (i + j) / 2 + 1; i = j + 1
    return r


def metrics(y, p):
    y = np.asarray(y, float); p = np.asarray(p, float); e = p - y
    out = {"n": int(len(y)), "mae": float(np.abs(e).mean()), "rmse": float(np.sqrt((e ** 2).mean()))}
    ss = ((y - y.mean()) ** 2).sum(); out["r2"] = float(1 - (e ** 2).sum() / ss) if ss > 0 else float("nan")
    out["spearman"] = float(np.corrcoef(rank(y), rank(p))[0, 1]) if p.std() > 1e-12 and y.std() > 1e-12 else float("nan")
    return {k: (None if isinstance(v, float) and v != v else round(v, 4) if isinstance(v, float) else v) for k, v in out.items()}


def cols_for(rows, col, target):
    X, bad = matrix(rows, col)
    keep = [i for i, x in enumerate(X) if x is not None and rows[i].get(target, "") not in ("", None)]
    if not keep: raise ValueError(f"no usable rows (composition and '{target}')")
    return [X[i] for i in keep], [float(rows[i][target]) for i in keep], keep, bad


def split_rows(rows, col, group, frac, seed):
    rng = np.random.default_rng(seed)
    keys = []
    for r in rows:
        try: keys.append(chemsys(r[col]) if group == "chemsys" else str(reduced_key(r[col])) if group == "formula" else None)
        except ValueError: keys.append("__bad__")
    idx = np.arange(len(rows))
    if group == "none":
        order = rng.permutation(idx); groups = [[i] for i in order]
    else:
        uniq = sorted({k for k in keys}); rng.shuffle(uniq); by = {}
        for i, k in enumerate(keys): by.setdefault(k, []).append(i)
        groups = [by[k] for k in uniq]
    sets = [[], [], []]; target = [f * len(rows) for f in frac]
    for g in sorted(groups, key=lambda g: -len(g)) if group != "none" else groups:
        k = max(range(3), key=lambda j: target[j] - len(sets[j]))
        sets[k] += g
    return sets


def leakage(a_rows, b_rows, col):
    ka = {reduced_key(r[col]) for r in a_rows}; kb = {reduced_key(r[col]) for r in b_rows}
    ca = {chemsys(r[col]) for r in a_rows}; cb = {chemsys(r[col]) for r in b_rows}
    return {"shared_formulas": len(ka & kb), "shared_chemical_systems": len(ca & cb), "test_formulas": len(kb), "test_chemical_systems": len(cb),
            "test_fraction_in_shared_chemsys": round(sum(chemsys(r[col]) in ca for r in b_rows) / max(1, len(b_rows)), 4)}


def report(train, test, col, target, model, seed):
    Xt, yt, _, _ = cols_for(train, col, target); Xe, ye, _, _ = cols_for(test, col, target)
    out = {"n_train": len(yt), "n_test": len(ye), "leakage": leakage(train, test, col), "metrics": {}}
    for kind in dict.fromkeys(["mean", "knn", model]):
        p, _ = Model(kind, seed).fit(Xt, yt).predict(Xe); out["metrics"][kind] = metrics(ye, p)
    m = out["metrics"][model]; base = out["metrics"]["mean"]
    out["skill_vs_mean_baseline"] = round(1 - m["mae"] / base["mae"], 4) if base["mae"] else None
    out["verdict"] = "model beats the mean baseline and k-NN" if m["mae"] < base["mae"] and m["mae"] <= out["metrics"]["knn"]["mae"] else "model does NOT clearly beat both baselines"
    return out


def cv(rows, col, target, model, folds, group, seed):
    X, y, keep, _ = cols_for(rows, col, target); sub = [rows[i] for i in keep]
    sets = [s for s in [None]]; rng = np.random.default_rng(seed)
    if group == "none": order = rng.permutation(len(sub)); parts = [list(order[i::folds]) for i in range(folds)]
    else:
        keys = [chemsys(r[col]) if group == "chemsys" else str(reduced_key(r[col])) for r in sub]; uniq = sorted(set(keys)); rng.shuffle(uniq)
        fold_of = {k: i % folds for i, k in enumerate(uniq)}; parts = [[i for i, k in enumerate(keys) if fold_of[k] == f] for f in range(folds)]
    res = {}
    for kind in dict.fromkeys(["mean", "knn", model]):
        maes = []
        for f in range(folds):
            te = parts[f]; tr = [i for g in range(folds) if g != f for i in parts[g]]
            if not te or not tr: continue
            p, _ = Model(kind, seed).fit([X[i] for i in tr], [y[i] for i in tr]).predict([X[i] for i in te]); maes.append(metrics([y[i] for i in te], p)["mae"])
        res[kind] = {"mae_mean": round(float(np.mean(maes)), 4), "mae_sd": round(float(np.std(maes)), 4), "folds": len(maes)}
    return {"n": len(y), "group": group, "cv_mae": res}


def write_rows(path, rows):
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n"); w.writeheader(); [w.writerow(r) for r in rows]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("featurize"); s.add_argument("csv"); s.add_argument("--col", default="composition"); s.add_argument("--out", required=True)
    s = sub.add_parser("split"); s.add_argument("csv"); s.add_argument("--col", default="composition"); s.add_argument("--group", default="chemsys", choices=["chemsys", "formula", "none"])
    s.add_argument("--frac", default="0.8,0.1,0.1"); s.add_argument("--seed", type=int, default=0); s.add_argument("--out", required=True)
    s = sub.add_parser("leakage"); s.add_argument("train"); s.add_argument("test"); s.add_argument("--col", default="composition")
    for n in ("evaluate", "cv", "predict"):
        s = sub.add_parser(n)
        if n == "evaluate": s.add_argument("train"); s.add_argument("test")
        elif n == "predict": s.add_argument("train"); s.add_argument("queries")
        else: s.add_argument("csv")
        s.add_argument("--col", default="composition"); s.add_argument("--target", required=True); s.add_argument("--model", default="rf", choices=["mean", "knn", "ridge", "rf", "gbm"]); s.add_argument("--seed", type=int, default=0); s.add_argument("--out")
        if n == "cv": s.add_argument("--folds", type=int, default=5); s.add_argument("--group", default="none", choices=["chemsys", "formula", "none"])
        if n == "predict": s.add_argument("--exclude-self", action="store_true")
    a = ap.parse_args()
    if np is None and a.cmd not in ("leakage",): sys.exit("error: numpy required: pip install numpy")
    if a.cmd == "featurize":
        rows = read_rows(a.csv); X, bad = matrix(rows, a.col); names = feature_names(); out = []
        for r, x in zip(rows, X):
            if x is not None: out.append({**r, **{n: round(v, 6) for n, v in zip(names, x)}})
        write_rows(a.out, out); print(json.dumps({"rows": len(out), "unreadable": bad, "features": len(names), "out": a.out}))
    elif a.cmd == "split":
        rows = read_rows(a.csv); frac = [float(x) for x in a.frac.split(",")]
        if len(frac) != 3 or abs(sum(frac) - 1) > 1e-6: raise ValueError("--frac needs three fractions summing to 1")
        sets = split_rows(rows, a.col, a.group, frac, a.seed); os.makedirs(a.out, exist_ok=True)
        for name, idx in zip(("train", "valid", "test"), sets): write_rows(os.path.join(a.out, f"{name}.csv"), [rows[i] for i in sorted(idx)])
        tr, va, te = ([rows[i] for i in s_] for s_ in sets)
        info = {"group": a.group, "seed": a.seed, "sizes": [len(tr), len(va), len(te)], "train_vs_test": leakage(tr, te, a.col) if tr and te else {}}
        small = [n for n, s_, f in zip(("train", "valid", "test"), (tr, va, te), frac) if len(s_) < 0.5 * f * len(rows)]
        if small: info["warning"] = f"{', '.join(small)} set(s) far smaller than requested: the data has few {a.group} groups; use --group none or a finer group"
        json.dump(info, open(os.path.join(a.out, "split.json"), "w"), indent=1); print(json.dumps(info))
    elif a.cmd == "leakage": print(json.dumps(leakage(read_rows(a.train), read_rows(a.test), a.col)))
    elif a.cmd == "evaluate":
        r = report(read_rows(a.train), read_rows(a.test), a.col, a.target, a.model, a.seed)
        if a.out:
            te = read_rows(a.test); Xt, yt, _, _ = cols_for(read_rows(a.train), a.col, a.target); Xe, ye, keep, _ = cols_for(te, a.col, a.target)
            p, sd = Model(a.model, a.seed).fit(Xt, yt).predict(Xe)
            write_rows(a.out, [{a.col: te[i][a.col], "y_true": y, "y_pred": round(float(pp), 5), "pred_std": round(float(ss), 5)} for i, y, pp, ss in zip(keep, ye, p, sd)])
        print(json.dumps(r, indent=1))
    elif a.cmd == "cv": print(json.dumps(cv(read_rows(a.csv), a.col, a.target, a.model, a.folds, a.group, a.seed), indent=1))
    else:
        if a.exclude_self and a.model != "knn": raise ValueError("--exclude-self works only with the knn model; for rf, gbm and ridge remove the query rows from the training table first (matdata.py filter --not-in)")
        tr = read_rows(a.train); q = read_rows(a.queries); Xt, yt, _, _ = cols_for(tr, a.col, a.target); Xq, bad = matrix(q, a.col)
        ok_i = [i for i, x in enumerate(Xq) if x is not None]
        m = Model(a.model, a.seed).fit(Xt, yt); p, sd = m.predict([Xq[i] for i in ok_i], exclude_self=a.exclude_self)
        train_keys = {reduced_key(r[a.col]) for r in tr}; res = []
        for i, pp, ss in zip(ok_i, p, sd): res.append({**q[i], f"{a.target}_pred": round(float(pp), 4), f"{a.target}_pred_std": round(float(ss), 4), "in_train": int(reduced_key(q[i][a.col]) in train_keys)})
        if a.out: write_rows(a.out, res)
        print(json.dumps({"predicted": len(res), "unreadable": bad, "in_train": sum(r["in_train"] for r in res), "out": a.out, "model": a.model}))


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
