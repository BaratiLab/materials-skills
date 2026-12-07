#!/usr/bin/env python3
"""Get and audit materials datasets (stdlib; matminer only for `fetch`; crystal-structure-tools for formulas).

  datasets  python matdata.py datasets                                              the Matbench tasks: size, target, unit, kind
  fetch     python matdata.py fetch matbench_steels --out steels.csv                download through matminer and flatten to CSV
  summary   python matdata.py summary data.csv --comp composition --target y        size, target stats, duplicates, elements, chemical systems
  audit     python matdata.py audit data.csv --comp composition --target y [--tol 0.1]   duplicate formulas whose targets disagree
  filter    python matdata.py filter data.csv --comp composition [--has Fe,Ni] [--only Fe,Ni,Cr] [--where "y>1.0"] [--not-in other.csv --not-in-col composition] --out sub.csv
            --not-in drops every row whose reduced formula appears in other.csv (use it to remove the candidates from the training table); --keep-in keeps only those rows (the labelled candidates)

Most failures in materials ML begin in the table: duplicates with conflicting labels, one chemical family dominating, targets in mixed units. `summary` and `audit` show these before a model is trained.
"""
import argparse, csv, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "crystal-structure-tools", "scripts"))
try: import crystal as C
except ImportError: C = None

# name: (rows, target, unit, input, kind), from the Matbench v0.1 benchmark description (Dunn et al. 2020)
MATBENCH = {
    "matbench_dielectric": (4764, "refractive index n", "", "structure", "regression"),
    "matbench_expt_gap": (4604, "experimental band gap", "eV", "composition", "regression"),
    "matbench_expt_is_metal": (4921, "experimental metallicity", "", "composition", "classification"),
    "matbench_glass": (5680, "metallic glass formability", "", "composition", "classification"),
    "matbench_jdft2d": (636, "exfoliation energy (DFT)", "meV/atom", "structure", "regression"),
    "matbench_log_gvrh": (10987, "log10 shear modulus (DFT)", "log10 GPa", "structure", "regression"),
    "matbench_log_kvrh": (10987, "log10 bulk modulus (DFT)", "log10 GPa", "structure", "regression"),
    "matbench_mp_e_form": (132752, "formation energy (DFT)", "eV/atom", "structure", "regression"),
    "matbench_mp_gap": (106113, "PBE band gap (DFT)", "eV", "structure", "regression"),
    "matbench_mp_is_metal": (106113, "metallicity (DFT)", "", "structure", "classification"),
    "matbench_perovskites": (18928, "formation energy of perovskites (DFT)", "eV/unit cell", "structure", "regression"),
    "matbench_phonons": (1265, "last phonon DOS peak", "1/cm", "structure", "regression"),
    "matbench_steels": (312, "yield strength", "MPa", "composition", "regression"),
}


def datasets():
    return [{"name": k, "rows": v[0], "target": v[1], "unit": v[2], "input": v[3], "kind": v[4]} for k, v in MATBENCH.items()]


def fetch(name, out):
    if name not in MATBENCH: raise ValueError(f"unknown dataset '{name}'; run `datasets`")
    try: from matminer.datasets import load_dataset
    except ImportError: raise ValueError("matminer is required for fetch (pip install matminer); it downloads the dataset from figshare")
    df = load_dataset(name)
    inp = MATBENCH[name][3]; tgt = [c for c in df.columns if c not in ("composition", "structure")][0]
    with open(out, "w", newline="") as f:
        tgt_name = re.sub(r"\W+", "_", tgt).strip("_")
        w = csv.writer(f); w.writerow(["composition", tgt_name])
        for _, r in df.iterrows():
            comp = r["composition"] if "composition" in df.columns else r["structure"].composition.reduced_formula
            w.writerow([str(comp), r[tgt]])
    return {"dataset": name, "rows": len(df), "target_column": tgt_name, "unit": MATBENCH[name][2], "file": out, "note": "structure datasets are flattened to reduced formula and target; fetch structures with matminer directly if you need coordinates"}


def read(path):
    with open(path, newline="") as f: return list(csv.DictReader(f))


def key(text):
    if C is None: raise ValueError("crystal-structure-tools is needed to parse formulas")
    c = C.reduced(C.parse_formula(text.strip())); t = sum(c.values())
    return tuple(sorted((e, round(v / t, 4)) for e, v in c.items()))


def fmt(k): return "".join(f"{e}{f:g}" for e, f in k)


def loaded(rows, comp, target=None):
    out, bad = [], []
    for i, r in enumerate(rows):
        if comp not in r: raise ValueError(f"column '{comp}' not in file")
        try: k = key(r[comp])
        except (ValueError, KeyError): bad.append(r[comp]); continue
        y = None
        if target:
            if target not in r: raise ValueError(f"column '{target}' not in file")
            try: y = float(r[target])
            except ValueError: bad.append(r[comp]); continue
        out.append((k, y, r))
    return out, bad


def pct(v, q):
    v = sorted(v); i = q * (len(v) - 1); lo = int(math.floor(i)); hi = min(lo + 1, len(v) - 1); return v[lo] + (v[hi] - v[lo]) * (i - lo)


def summary(path, comp, target=None):
    rows = read(path); data, bad = loaded(rows, comp, target)
    if not data: raise ValueError("no usable rows")
    keys = [d[0] for d in data]; uniq = set(keys)
    els = {}
    for k in uniq:
        for e, _ in k: els[e] = els.get(e, 0) + 1
    systems = {}
    for k in uniq: s = tuple(sorted(e for e, _ in k)); systems[s] = systems.get(s, 0) + 1
    top = sorted(systems.items(), key=lambda x: -x[1])[:3]
    out = {"rows": len(rows), "usable": len(data), "unusable": len(bad), "unusable_examples": bad[:5], "unique_formulas": len(uniq), "duplicate_rows": len(data) - len(uniq),
           "n_elements": len(els), "most_common_elements": sorted(els.items(), key=lambda x: -x[1])[:8], "chemical_systems": len(systems),
           "largest_systems": [{"elements": "-".join(s), "formulas": n} for s, n in top], "largest_system_share": round(top[0][1] / len(uniq), 4)}
    if target:
        y = [d[1] for d in data]; m = sum(y) / len(y)
        out["target"] = {"min": min(y), "q25": round(pct(y, .25), 4), "median": round(pct(y, .5), 4), "q75": round(pct(y, .75), 4), "max": max(y), "mean": round(m, 4),
                         "sd": round(math.sqrt(sum((v - m) ** 2 for v in y) / len(y)), 4), "zeros": sum(v == 0 for v in y)}
        out["mean_baseline_mae"] = round(sum(abs(v - m) for v in y) / len(y), 4)
    flags = []
    if out["duplicate_rows"]: flags.append(f"{out['duplicate_rows']} rows repeat a formula: audit them before splitting")
    if out["largest_system_share"] > 0.15: flags.append(f"one chemical system holds {out['largest_system_share']:.0%} of formulas: a random split will leak it")
    if bad: flags.append(f"{len(bad)} rows could not be parsed")
    out["flags"] = flags
    return out


def audit(path, comp, target, tol=0.1):
    data, bad = loaded(read(path), comp, target); groups = {}
    for k, y, r in data: groups.setdefault(k, []).append(y)
    dup = {k: v for k, v in groups.items() if len(v) > 1}; conflicts = []
    for k, v in dup.items():
        spread = max(v) - min(v); scale = max(abs(sum(v) / len(v)), 1e-9)
        if spread > tol * scale and spread > 0: conflicts.append({"formula": fmt(k), "n": len(v), "values": [round(x, 4) for x in v], "spread": round(spread, 4)})
    conflicts.sort(key=lambda c: -c["spread"])
    return {"duplicated_formulas": len(dup), "rows_in_duplicates": sum(len(v) for v in dup.values()), "conflicting_formulas": len(conflicts), "tolerance": f"{tol:.0%} of the mean",
            "worst": conflicts[:10], "advice": "average or drop conflicting labels, and keep all copies of a formula in the same split" if conflicts else "no conflicting duplicate labels at this tolerance"}


def filt(path, comp, out, has=None, only=None, where=None, not_in=None, keep_in=None):
    rows = read(path); keep = []
    def formulas(spec): return {key(r[spec[1]]) for r in read(spec[0]) if spec[1] in r and r[spec[1]].strip()}
    drop = formulas(not_in) if not_in else set(); only_these = formulas(keep_in) if keep_in else None
    pw = re.fullmatch(r"\s*(\w+)\s*(>=|<=|==|!=|>|<)\s*(-?[\d.eE+-]+)\s*", where) if where else None
    if where and not pw: raise ValueError(f"bad --where '{where}' (use e.g. gap>1.0)")
    ops = {">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b, ">": lambda a, b: a > b, "<": lambda a, b: a < b}
    for r in rows:
        try: k = key(r[comp]); els = {e for e, _ in k}
        except (ValueError, KeyError): continue
        if k in drop or (only_these is not None and k not in only_these): continue
        if has and not set(has) <= els: continue
        if only and not els <= set(only): continue
        if pw:
            try: v = float(r[pw.group(1)])
            except (KeyError, ValueError): continue
            if not ops[pw.group(2)](v, float(pw.group(3))): continue
        keep.append(r)
    if not keep: raise ValueError("no rows match")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(keep)
    return {"in": len(rows), "kept": len(keep), "file": out}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("datasets")
    s = sub.add_parser("fetch"); s.add_argument("name"); s.add_argument("--out", required=True)
    s = sub.add_parser("summary"); s.add_argument("csv"); s.add_argument("--comp", default="composition"); s.add_argument("--target")
    s = sub.add_parser("audit"); s.add_argument("csv"); s.add_argument("--comp", default="composition"); s.add_argument("--target", required=True); s.add_argument("--tol", type=float, default=0.1)
    s = sub.add_parser("filter"); s.add_argument("csv"); s.add_argument("--comp", default="composition"); s.add_argument("--has"); s.add_argument("--only"); s.add_argument("--where"); s.add_argument("--not-in"); s.add_argument("--not-in-col", default="composition"); s.add_argument("--keep-in"); s.add_argument("--keep-in-col", default="composition"); s.add_argument("--out", required=True)
    a = ap.parse_args()
    sp = lambda x: x.split(",") if x else None
    if a.cmd == "datasets": r = datasets()
    elif a.cmd == "fetch": r = fetch(a.name, a.out)
    elif a.cmd == "summary": r = summary(a.csv, a.comp, a.target)
    elif a.cmd == "audit": r = audit(a.csv, a.comp, a.target, a.tol)
    else: r = filt(a.csv, a.comp, a.out, sp(a.has), sp(a.only), a.where, (a.not_in, a.not_in_col) if a.not_in else None, (a.keep_in, a.keep_in_col) if a.keep_in else None)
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
