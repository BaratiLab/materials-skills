#!/usr/bin/env python3
"""Exchange-correlation functional checks: exact constraints on an exchange enhancement factor, benchmark errors per dataset, normalized error ratios against a baseline, and split integrity.

  constraints  python xc.py constraints --form pbe            |  constraints --expr "1 + k - k/(1 + mu*s**2/k)" --param k=0.804 --param mu=0.21951
               uniform-gas limit Fx(0)=1, small-s gradient coefficient (vs GE2 10/81 and PBE 0.2195), local Lieb-Oxford bound Fx <= 1.804, positivity, monotonicity
  errors       python xc.py errors energies.csv [--baseline wB97M-V] [--split split]
               per-dataset MAE and RMSD (kcal/mol), weighted total (WTMAD-2 style), normalized error ratios against a baseline column
  splits       python xc.py splits energies.csv --split split          no reaction in two splits; fitting must touch train only

CSV columns for errors: dataset, reaction (id), reference, and one column per functional (kcal/mol); optional split (train/val/test). Standard library only.
"""
import argparse, ast, csv, json, math, operator, statistics as st, sys

FORMS = {"lda": ("1", {}), "pbe": ("1 + k - k/(1 + mu*s**2/k)", {"k": 0.804, "mu": 0.2195149727645171}),
         "revpbe": ("1 + k - k/(1 + mu*s**2/k)", {"k": 1.245, "mu": 0.2195149727645171}),
         "rpbe": ("1 + k*(1 - exp(-mu*s**2/k))", {"k": 0.804, "mu": 0.2195149727645171}),
         "pbesol": ("1 + k - k/(1 + mu*s**2/k)", {"k": 0.804, "mu": 10 / 81})}
LO = 1.804; MU_GE = 10 / 81; WTMAD_K = 56.84      # local Lieb-Oxford bound (exchange); GE2 coefficient; GMTKN55 WTMAD-2 constant (kcal/mol)
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos}
FUN = {"exp": math.exp, "log": math.log, "sqrt": math.sqrt, "tanh": math.tanh, "atan": math.atan, "sinh": math.sinh, "asinh": math.asinh, "abs": abs}


def compile_expr(expr, params):
    tree = ast.parse(expr, mode="eval")
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id not in FUN and n.id != "s" and n.id not in params and n.id not in ("pi",): raise ValueError(f"unknown name '{n.id}' in expression")
        if isinstance(n, (ast.Attribute, ast.Subscript, ast.Lambda, ast.Compare, ast.IfExp, ast.ListComp)): raise ValueError("only arithmetic, s, parameters and exp/log/sqrt/tanh/atan/asinh are allowed")
    def ev(n, s):
        if isinstance(n, ast.Expression): return ev(n.body, s)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return float(n.value)
        if isinstance(n, ast.Name): return s if n.id == "s" else math.pi if n.id == "pi" else params[n.id]
        if isinstance(n, ast.BinOp): return OPS[type(n.op)](ev(n.left, s), ev(n.right, s))
        if isinstance(n, ast.UnaryOp): return OPS[type(n.op)](ev(n.operand, s))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FUN: return FUN[n.func.id](*[ev(a, s) for a in n.args])
        raise ValueError("unsupported expression element")
    return lambda s: ev(tree, s)


def constraints(expr, params, smax=10.0, n=2001):
    F = compile_expr(expr, params); grid = [smax * i / (n - 1) for i in range(n)]; vals = [F(s) for s in grid]
    h = 1e-3; mu = (F(h) - F(0)) / h ** 2
    viol = [round(s, 3) for s, v in zip(grid, vals) if v > LO + 1e-9]; mono = all(b >= a - 1e-12 for a, b in zip(vals, vals[1:]))
    return {"Fx(0)": round(vals[0], 8), "uniform_gas_limit": abs(vals[0] - 1) < 1e-8, "mu_small_s": round(mu, 5), "mu_GE2": round(MU_GE, 5), "mu_PBE": 0.21951,
            "max_Fx_on_grid": round(max(vals), 5), "s_max": smax, "lieb_oxford_local_bound_1.804": not viol, "first_violation_s": viol[0] if viol else None,
            "positive": min(vals) > 0, "monotone_nondecreasing": mono,
            "note": "the local bound Fx <= 1.804 is sufficient, not necessary, for the global Lieb-Oxford bound; correlation and meta-GGA terms need their own checks"}


def load(path):
    r = list(csv.DictReader(open(path)))
    if not r: raise ValueError("empty CSV")
    for k in ("dataset", "reaction", "reference"):
        if k not in r[0]: raise ValueError(f"column '{k}' missing")
    return r


def errors(rows, baseline=None, split=None, only=None):
    if split and only: rows = [r for r in rows if r.get(split) == only]
    funcs = [c for c in rows[0] if c not in ("dataset", "reaction", "reference", split, "weight") and c]
    if baseline and baseline not in funcs: raise ValueError(f"baseline column '{baseline}' not found")
    by = {}
    for r in rows: by.setdefault(r["dataset"], []).append(r)
    out = {"n_reactions": len(rows), "datasets": {}, "functionals": funcs}
    tot = {f: [0.0, 0] for f in funcs}
    for d, rs in sorted(by.items()):
        ref = [float(r["reference"]) for r in rs]; mabs = st.fmean(abs(v) for v in ref); row = {"n": len(rs), "mean_abs_ref": round(mabs, 3)}
        for f in funcs:
            e = [float(r[f]) - v for r, v in zip(rs, ref)]; mae = st.fmean(abs(x) for x in e)
            row[f] = {"mae": round(mae, 4), "rmsd": round(math.sqrt(st.fmean(x * x for x in e)), 4)}
            w = WTMAD_K / mabs if mabs > 0 else 0.0; tot[f][0] += len(rs) * w * mae; tot[f][1] += len(rs)
        if baseline:
            for f in funcs:
                if f != baseline and row[baseline]["mae"] > 0: row[f]["ratio_to_" + baseline] = round(row[f]["mae"] / row[baseline]["mae"], 4)
        out["datasets"][d] = row
    out["wtmad2_style"] = {f: round(a / n, 4) for f, (a, n) in tot.items()}
    if baseline:
        out["mean_normalized_error_ratio"] = {f: round(st.fmean(v[f]["ratio_to_" + baseline] for v in out["datasets"].values() if "ratio_to_" + baseline in v[f]), 4) for f in funcs if f != baseline}
        out["datasets_better_than_baseline"] = {f: sum(v[f]["mae"] < v[baseline]["mae"] for v in out["datasets"].values()) for f in funcs if f != baseline}
    out["note"] = "WTMAD-2 weights each dataset by 56.84 kcal/mol over its mean |reference| (GMTKN55 convention); report the split, and SCF results separately from non-SCF"
    return out


def splits(rows, split):
    if split not in rows[0]: raise ValueError(f"split column '{split}' missing")
    seen = {}
    for r in rows: seen.setdefault((r["dataset"], r["reaction"]), set()).add(r[split])
    multi = [k for k, v in seen.items() if len(v) > 1]
    cnt = {}
    for r in rows: cnt[r[split]] = cnt.get(r[split], 0) + 1
    return {"counts": cnt, "reactions_in_several_splits": len(multi), "examples": [f"{a}/{b}" for a, b in multi[:5]], "clean": not multi,
            "rule": "fit parameters on train only; choose among candidates on validation; touch test once"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("constraints"); s.add_argument("--form"); s.add_argument("--expr"); s.add_argument("--param", action="append", default=[]); s.add_argument("--smax", type=float, default=10.0)
    s = sub.add_parser("errors"); s.add_argument("csv"); s.add_argument("--baseline"); s.add_argument("--split"); s.add_argument("--only")
    s = sub.add_parser("splits"); s.add_argument("csv"); s.add_argument("--split", default="split")
    a = ap.parse_args()
    if a.cmd == "constraints":
        if a.form:
            if a.form not in FORMS: raise ValueError(f"known forms: {', '.join(FORMS)}")
            expr, params = FORMS[a.form]
        elif a.expr: expr, params = a.expr, {}
        else: raise ValueError("give --form or --expr")
        params = {**params, **{k: float(v) for k, v in (p.split("=") for p in a.param)}}
        o = {"expression": expr, "params": params, **constraints(expr, params, a.smax)}
    elif a.cmd == "errors": o = errors(load(a.csv), a.baseline, a.split, a.only)
    else: o = splits(load(a.csv), a.split)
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
    except (ValueError, OSError, SyntaxError, ZeroDivisionError) as e: sys.exit(f"error: {e}")
    except KeyError as e: sys.exit(f"error: missing column, key or name {e} in the input{_columns_hint()}\n  if your column has another name, pass it with the skill's column flag (see --help)")
    except (IndexError, StopIteration, EOFError) as e: sys.exit(f"error: input is empty or malformed ({type(e).__name__}{': ' + str(e) if str(e) else ''})")
    except Exception as e:
        if type(e).__name__ in ("UnknownFileTypeError", "BadZipFile", "UnpicklingError"): sys.exit(f"error: cannot read the input file ({type(e).__name__}: {e})")
        raise
