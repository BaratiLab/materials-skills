#!/usr/bin/env python3
"""Evaluate materials models and generators honestly (numpy; crystal-structure-tools optional for charge and structure checks).

  metrics    python mateval.py metrics preds.csv --true y_true --pred y_pred [--group col] [--train-mean 1.2]
  compare    python mateval.py compare preds.csv --true y --a model_a --b model_b [--boot 4000 --seed 0]
  generator  python mateval.py generator gen.csv --col composition --train train.csv [--train-col composition]
  cifs       python mateval.py cifs DIR [--train-formulas formulas.txt]                          validity and uniqueness of generated structures

`metrics` reports MAE, RMSE, R2 and Spearman against the mean-prediction baseline and per group. `compare` bootstraps the paired absolute-error difference of two models on the same rows,
so "model A is better" comes with a confidence interval. `generator` scores a list of generated compositions: validity (parses, charge-neutral where that applies), uniqueness, novelty against the
training set, element coverage and diversity. These are the checks a crystal or MOF generator must pass before a number about its stability or properties means anything.
"""
import argparse, csv, glob, json, math, os, re, sys
try:
    import numpy as np
except ImportError:   # --help works without numpy; every command reports the missing package
    np = None

HERE = os.path.dirname(os.path.abspath(__file__))
for cand in (os.path.join(HERE, "..", "..", "crystal-structure-tools", "scripts"),):
    if os.path.exists(os.path.join(cand, "crystal.py")): sys.path.insert(0, cand)
try: import crystal as C
except ImportError: C = None


def read(path):
    with open(path, newline="") as f: return list(csv.DictReader(f))


def column(rows, name):
    try: return np.array([float(r[name]) for r in rows])
    except (KeyError, ValueError): raise ValueError(f"column '{name}' must exist and be numeric in every row")


def rank(a):
    o = np.argsort(a); r = np.empty(len(a)); i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and a[o[j + 1]] == a[o[i]]: j += 1
        r[o[i:j + 1]] = (i + j) / 2 + 1; i = j + 1
    return r


def basic(y, p):
    e = p - y; ss = ((y - y.mean()) ** 2).sum()
    sp = float(np.corrcoef(rank(y), rank(p))[0, 1]) if p.std() > 1e-12 and y.std() > 1e-12 else None
    return {"n": int(len(y)), "mae": round(float(np.abs(e).mean()), 4), "rmse": round(float(math.sqrt((e ** 2).mean())), 4), "r2": round(float(1 - (e ** 2).sum() / ss), 4) if ss > 0 else None, "spearman": None if sp is None else round(sp, 4)}


def metrics(rows, ytrue, ypred, group=None, train_mean=None):
    y = column(rows, ytrue); p = column(rows, ypred)
    if len(y) < 3: raise ValueError("need at least three rows")
    base = float(train_mean) if train_mean is not None else float(y.mean())
    out = {"model": basic(y, p), "mean_baseline": basic(y, np.full(len(y), base)),
           "baseline_source": "training mean supplied" if train_mean is not None else "mean of the test targets (optimistic: use --train-mean)"}
    out["skill_vs_baseline"] = round(1 - out["model"]["mae"] / out["mean_baseline"]["mae"], 4) if out["mean_baseline"]["mae"] else None
    if group:
        gs = sorted({r[group] for r in rows}); out["by_group"] = {}
        for g in gs:
            idx = [i for i, r in enumerate(rows) if r[group] == g]
            if len(idx) >= 3: out["by_group"][g] = basic(y[idx], p[idx])
            else: out["by_group"][g] = {"n": len(idx), "note": "too few rows"}
    return out


def compare(rows, ytrue, a, b, boot=4000, seed=0):
    y = column(rows, ytrue); pa = column(rows, a); pb = column(rows, b); ea = np.abs(pa - y); eb = np.abs(pb - y)
    d = ea - eb; rng = np.random.default_rng(seed); n = len(d)
    bs = np.array([d[rng.integers(0, n, n)].mean() for _ in range(boot)])
    lo, hi = float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
    verdict = f"{a} is better (lower MAE)" if hi < 0 else f"{b} is better (lower MAE)" if lo > 0 else "no significant difference at 95%"
    return {"n": n, "mae_a": round(float(ea.mean()), 4), "mae_b": round(float(eb.mean()), 4), "mae_a_minus_b": round(float(d.mean()), 4), "ci95": [round(lo, 4), round(hi, 4)], "bootstraps": boot, "verdict": verdict,
            "caveat": "rows are treated as independent; with grouped data (same chemical system) the interval is too narrow"}


def comp_key(text):
    s = text.strip()
    if C is None: raise ValueError("crystal-structure-tools is needed to parse formulas")
    c = C.reduced(C.parse_formula(s)); t = sum(c.values()); return tuple(sorted((e, round(v / t, 4)) for e, v in c.items()))


def vector(key, els):
    v = np.zeros(len(els)); [v.__setitem__(els.index(e), f) for e, f in key]; return v


def generator(gen_rows, col, train_rows, train_col):
    keys, valid, charged, bad = [], 0, 0, []
    for r in gen_rows:
        try: k = comp_key(r[col]); comp = C.parse_formula(r[col])
        except (ValueError, KeyError): bad.append(r.get(col, "")); continue
        valid += 1
        sols, how = C.charge_balance(comp)
        if how in ("intermetallic", "elemental", "organic") or sols: charged += 1; keys.append(k)
    train = set()
    for r in train_rows:
        try: train.add(comp_key(r[train_col]))
        except (ValueError, KeyError): pass
    n = len(gen_rows)
    if n == 0: raise ValueError("no generated rows")
    uniq = set(keys); novel = [k for k in uniq if k not in train]
    els = sorted({e for k in keys for e, _ in k}); out = {"n_generated": n, "parseable": round(valid / n, 4), "charge_plausible_or_not_applicable": round(charged / n, 4),
         "valid": round(charged / n, 4), "unique": round(len(uniq) / max(1, charged), 4), "novel_of_unique": round(len(novel) / max(1, len(uniq)), 4), "n_unique_novel": len(novel),
         "n_elements_used": len(els), "chemical_systems": len({tuple(e for e, _ in k) for k in uniq}), "unparseable_examples": bad[:5]}
    if len(uniq) >= 2:
        V = np.array([vector(k, els) for k in list(uniq)[:600]]); D = np.sqrt(((V[:, None] - V[None]) ** 2).sum(-1)); n_ = len(V)
        out["mean_pairwise_distance"] = round(float(D.sum() / (n_ * (n_ - 1))), 4)
    cnt = {}
    for k in keys:
        for e, _ in k: cnt[e] = cnt.get(e, 0) + 1
    tot = sum(cnt.values()); out["element_entropy_bits"] = round(-sum(c / tot * math.log2(c / tot) for c in cnt.values()), 3) if tot else 0.0
    out["note"] = "validity here is a composition check; structure validity needs `cifs`. Novelty is exact reduced-formula match, so a polymorph of a known compound counts as known."
    return out


def cifs(dirpath, train_formulas=None):
    if C is None: raise ValueError("crystal-structure-tools is needed to read CIFs")
    files = sorted(glob.glob(os.path.join(dirpath, "*.cif")))
    if not files: raise ValueError(f"no .cif files in {dirpath}")
    res, seen, valid, reasons = [], {}, 0, {}
    known = set(x.strip() for x in open(train_formulas)) if train_formulas else set()
    for f in files:
        try: a = C.analyse(f)
        except ValueError as e: reasons["unreadable"] = reasons.get("unreadable", 0) + 1; continue
        if a["valid"]: valid += 1
        else:
            for p in a["problems"]: k = p.split(":")[0][:60]; reasons[k] = reasons.get(k, 0) + 1
        key = (a["formula"], round(a["volume_per_atom_A3"], 1)); seen[key] = seen.get(key, 0) + 1
        res.append(a)
    n = len(files)
    return {"n_files": n, "readable": len(res), "valid": round(valid / n, 4), "unique_formula_volume": round(len(seen) / max(1, len(res)), 4),
            "novel_formula": round(sum(a["formula"] not in known for a in res) / max(1, len(res)), 4) if known else None, "failure_reasons": reasons,
            "density_range_g_cm3": [min(a["density_g_cm3"] for a in res), max(a["density_g_cm3"] for a in res)] if res else None}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("metrics"); s.add_argument("csv"); s.add_argument("--true", required=True); s.add_argument("--pred", required=True); s.add_argument("--group"); s.add_argument("--train-mean", type=float)
    s = sub.add_parser("compare"); s.add_argument("csv"); s.add_argument("--true", required=True); s.add_argument("--a", required=True); s.add_argument("--b", required=True); s.add_argument("--boot", type=int, default=4000); s.add_argument("--seed", type=int, default=0)
    s = sub.add_parser("generator"); s.add_argument("csv"); s.add_argument("--col", default="composition"); s.add_argument("--train", required=True); s.add_argument("--train-col", default="composition")
    s = sub.add_parser("cifs"); s.add_argument("dir"); s.add_argument("--train-formulas")
    a = ap.parse_args()
    if np is None: sys.exit("error: numpy required: pip install numpy")
    if a.cmd == "metrics": r = metrics(read(a.csv), a.true, a.pred, a.group, a.train_mean)
    elif a.cmd == "compare": r = compare(read(a.csv), a.true, a.a, a.b, a.boot, a.seed)
    elif a.cmd == "generator": r = generator(read(a.csv), a.col, read(a.train), a.train_col)
    else: r = cifs(a.dir, a.train_formulas)
    print(json.dumps(r, indent=1))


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
