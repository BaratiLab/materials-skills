#!/usr/bin/env python3
"""Rank candidates on several objectives and choose the next batch to compute or test (standard library only).

  pareto  python select_batch.py pareto cands.csv --max pred_value --min e_above_hull_eV [--id id] [--where status=active] [--out p.csv]
  pick    python select_batch.py pick cands.csv --k 5 --max pred_value --sigma pred_sigma [--kappa 1.0] [--min-dist 0.2 --features f1,f2] [--out b.csv]

`pareto` gives each row a front number (1 = nothing beats it on every objective). `pick` scores one objective as value + kappa * sigma
(an upper confidence bound: kappa 0 exploits, a large kappa explores), takes the best-scoring rows first, and skips a row that is within
`--min-dist` of one already chosen in the normalised feature space, so the batch is not five copies of one idea. It is a transparent
heuristic for choosing what to run next, not Bayesian optimisation. Rows with a missing objective are reported and never chosen.
"""
import argparse, csv, json, math, sys


def read(path, cols, where=None):
    rows = list(csv.DictReader(open(path)))
    if where:
        if "=" not in where: raise ValueError("--where must look like COLUMN=VALUE, for example status=active")
        k, v = where.split("=", 1)
        if rows and k not in rows[0]: raise ValueError(f"column '{k}' not in {path}")
        rows = [r for r in rows if r[k] == v]
    if not rows: raise ValueError(f"{path} has no rows" + (f" with {where}" if where else ""))
    for c in cols:
        if c not in rows[0]: raise ValueError(f"column '{c}' not in {path}")
    return rows


def num(r, c):
    try: v = float(r[c])
    except (TypeError, ValueError): return None
    return v if math.isfinite(v) else None


def ident(rows, col):
    if col not in rows[0]: raise ValueError(f"id column '{col}' not found; pass --id")
    return col


def dominates(a, b):
    """a, b are tuples of values where bigger is better."""
    return all(x >= y for x, y in zip(a, b)) and any(x > y for x, y in zip(a, b))


def pareto(path, maximise, minimise, id_col="id", out=None, where=None):
    objs = [(c, 1) for c in maximise] + [(c, -1) for c in minimise]
    if not objs: raise ValueError("give at least one --max or --min objective")
    rows = read(path, [c for c, _ in objs], where); id_col = ident(rows, id_col)
    vec, missing = {}, []
    for i, r in enumerate(rows):
        v = [num(r, c) for c, _ in objs]
        if any(x is None for x in v): missing.append(r[id_col]); continue
        vec[i] = tuple(s * x for (c, s), x in zip(objs, v))
    left, front, res = set(vec), 1, {}
    while left:
        now = {i for i in left if not any(dominates(vec[j], vec[i]) for j in left if j != i)}
        for i in now: res[i] = front
        left -= now; front += 1
    out_rows = []
    for i, r in enumerate(rows):
        if i in res: out_rows.append({**r, "pareto_front": res[i]})
    out_rows.sort(key=lambda r: r["pareto_front"])
    if out and out_rows: write(out, out_rows)
    return {"objectives": {"maximise": maximise, "minimise": minimise}, "n_ranked": len(out_rows), "n_missing": len(missing), "missing": missing,
            "front_1": [r[id_col] for r in out_rows if r["pareto_front"] == 1], "fronts": max(res.values()) if res else 0}


def pick(path, k, maximise, minimise, sigma=None, kappa=1.0, features=None, min_dist=0.0, id_col="id", out=None, where=None):
    if (len(maximise) + len(minimise)) != 1: raise ValueError("pick scores ONE objective: give exactly one --max or --min (use pareto first to combine several)")
    if k < 1: raise ValueError("--k must be at least 1")
    if min_dist and not features: raise ValueError("--min-dist needs --features")
    obj, sign = (maximise[0], 1) if maximise else (minimise[0], -1)
    feats = features or []
    rows = read(path, [obj] + feats + ([sigma] if sigma else []), where); id_col = ident(rows, id_col)
    cand, missing = [], []
    for r in rows:
        v = num(r, obj); s = num(r, sigma) if sigma else 0.0
        f = [num(r, c) for c in feats]
        if v is None or s is None or any(x is None for x in f): missing.append(r[id_col]); continue
        cand.append((sign * v + kappa * max(s, 0.0), r, f))
    lo = [min(c[2][j] for c in cand) for j in range(len(feats))] if cand else []
    hi = [max(c[2][j] for c in cand) for j in range(len(feats))] if cand else []
    def z(f): return [(x - a) / (b - a) if b > a else 0.0 for x, a, b in zip(f, lo, hi)]
    cand.sort(key=lambda c: -c[0])
    chosen, skipped = [], []
    for score, r, f in cand:
        if len(chosen) == k: break
        near = next((c for c in chosen if min_dist and math.dist(z(f), c["z"]) < min_dist), None)
        if near: skipped.append({"id": r[id_col], "too_close_to": near["row"][id_col]}); continue
        chosen.append({"score": score, "row": r, "z": z(f)})
    out_rows = [{**c["row"], "batch_rank": i + 1, "ucb_score": round(c["score"], 6)} for i, c in enumerate(chosen)]
    if out and out_rows: write(out, out_rows)
    return {"objective": ("max " if sign > 0 else "min ") + obj, "kappa": kappa if sigma else None, "k_requested": k, "k_chosen": len(chosen),
            "batch": [{"rank": i + 1, "id": c["row"][id_col], "score": round(c["score"], 6)} for i, c in enumerate(chosen)],
            "skipped_for_diversity": skipped, "n_missing": len(missing), "missing": missing,
            "note": "the score is value + kappa*sigma for a maximised objective and -value + kappa*sigma for a minimised one"}


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("pareto", "pick"):
        s = sub.add_parser(name); s.add_argument("csv"); s.add_argument("--max", action="append", default=[]); s.add_argument("--min", action="append", default=[]); s.add_argument("--id", default="id"); s.add_argument("--out"); s.add_argument("--where", help="only rows with COLUMN=VALUE, for example status=active on a pipeline candidates.csv")
        if name == "pick":
            s.add_argument("--k", type=int, required=True); s.add_argument("--sigma"); s.add_argument("--kappa", type=float, default=1.0)
            s.add_argument("--features", help="comma-separated numeric columns for the diversity filter"); s.add_argument("--min-dist", type=float, default=0.0)
    a = ap.parse_args()
    if a.cmd == "pareto": o = pareto(a.csv, a.max, a.min, a.id, a.out, a.where)
    else: o = pick(a.csv, a.k, a.max, a.min, a.sigma, a.kappa, a.features.split(",") if a.features else None, a.min_dist, a.id, a.out, a.where)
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
