#!/usr/bin/env python3
"""Formation energy and energy above the convex hull from energies you supply (standard library only).

  formation  python stability.py formation phases.csv [--out f.csv]
  hull       python stability.py hull phases.csv [--candidates A,B] [--tol 0.05] [--out h.csv]

phases.csv has one row per phase with columns `formula` and `energy_per_atom_eV`, all from ONE calculator. It must hold the elements
(a row such as `Cu` or `Ti`) and the competing compounds of the chemical space. Nothing is looked up: a missing competing phase makes
the hull too high and the candidate look more stable than it is, so the output always lists which phases the hull used.
"""
import argparse, csv, itertools, json, re, sys

TOK = re.compile(r"([A-Z][a-z]?|\(|\)|\d*\.?\d+)")


def parse(formula):
    """'Fe2O3' or 'Ca(OH)2' -> {'Fe': 2.0, 'O': 3.0}"""
    toks = TOK.findall(formula.strip())
    if not toks or "".join(toks) != formula.strip(): raise ValueError(f"cannot parse formula '{formula}'")
    stack, i = [{}], 0
    while i < len(toks):
        t = toks[i]
        if t == "(": stack.append({})
        elif t == ")":
            grp = stack.pop(); i, n = i + 1, 1.0
            if i < len(toks) and re.fullmatch(r"\d*\.?\d+", toks[i]): n = float(toks[i])
            else: i -= 1
            for k, v in grp.items(): stack[-1][k] = stack[-1].get(k, 0) + v * n
        elif re.fullmatch(r"[A-Z][a-z]?", t):
            n = 1.0
            if i + 1 < len(toks) and re.fullmatch(r"\d*\.?\d+", toks[i + 1]): n = float(toks[i + 1]); i += 1
            stack[-1][t] = stack[-1].get(t, 0) + n
        else: raise ValueError(f"unexpected number in '{formula}'")
        i += 1
    if len(stack) != 1: raise ValueError(f"unbalanced parentheses in '{formula}'")
    return stack[0]


def fractions(comp):
    n = sum(comp.values()); return {k: v / n for k, v in comp.items()}


def read(path):
    rows = []
    for r in csv.DictReader(open(path)):
        for c in ("formula", "energy_per_atom_eV"):
            if c not in r: raise ValueError(f"column '{c}' not in {path}")
        try: e = float(r["energy_per_atom_eV"])
        except ValueError: raise ValueError(f"energy of {r['formula']} is not a number: '{r['energy_per_atom_eV']}'")
        rows.append({"formula": r["formula"].strip(), "x": fractions(parse(r["formula"])), "e": e})
    if not rows: raise ValueError(f"{path} has no rows")
    return rows


def references(rows):
    ref = {}
    for r in rows:
        if len(r["x"]) == 1:
            el = next(iter(r["x"])); ref[el] = min(ref.get(el, 1e9), r["e"])
    need = {el for r in rows for el in r["x"]}
    miss = sorted(need - set(ref))
    if miss: raise ValueError("no elemental reference energy for " + ", ".join(miss) + " (add a row with just the element, from the same calculator)")
    return ref


def e_form(r, ref): return r["e"] - sum(f * ref[el] for el, f in r["x"].items())


def solve(A, b):
    """Gaussian elimination with partial pivoting; None if singular."""
    n = len(A); M = [row[:] + [bi] for row, bi in zip(A, b)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < 1e-10: return None
        M[c], M[p] = M[p], M[c]
        for i in range(n):
            if i != c:
                f = M[i][c] / M[c][c]
                for j in range(c, n + 1): M[i][j] -= f * M[c][j]
    return [M[i][n] / M[i][i] for i in range(n)]


def hull_energy(x, phases, elements):
    """Lowest energy per atom of any mixture of `phases` with composition x (Gibbs phase rule: at most len(elements) phases).
    Returns (energy, [(formula, fraction), ...]); None if x lies outside the hull of the phases."""
    best = None; k = len(elements)
    for size in range(1, k + 1):
        for combo in itertools.combinations(phases, size):
            # unknowns: amounts w_i >= 0 with sum_i w_i * x_i[el] = x[el] for each element; solve the first `size` independent rows
            rows = [[p["x"].get(el, 0.0) for p in combo] for el in elements]
            rhs = [x.get(el, 0.0) for el in elements]
            sol = None
            for pick in itertools.combinations(range(k), size):
                s = solve([rows[i] for i in pick], [rhs[i] for i in pick])
                if s is not None and all(abs(sum(rows[i][j] * s[j] for j in range(size)) - rhs[i]) < 1e-8 for i in range(k)): sol = s; break
            if sol is None or any(w < -1e-9 for w in sol): continue
            e = sum(w * p["e"] for w, p in zip(sol, combo))
            if best is None or e < best[0] - 1e-12: best = (e, [(p["formula"], round(w, 6)) for w, p in zip(sol, combo) if w > 1e-9])
    return best


def formation(path, out=None):
    rows = read(path); ref = references(rows)
    res = [{"formula": r["formula"], "energy_per_atom_eV": r["e"], "formation_energy_eV_atom": round(e_form(r, ref), 6)} for r in rows]
    if out: write(out, res)
    return {"calculator_note": "all energies must come from one calculator", "reference_energies_eV_atom": {k: round(v, 6) for k, v in sorted(ref.items())}, "phases": res}


def hull(path, candidates=None, tol=0.05, out=None, max_phases=60):
    rows = read(path); ref = references(rows)
    elements = sorted(ref)
    cands = set(candidates) if candidates else {r["formula"] for r in rows}
    unknown = sorted(cands - {r["formula"] for r in rows})
    if unknown: raise ValueError("candidates not in the table: " + ", ".join(unknown))
    res = []
    for r in rows:
        if r["formula"] not in cands: continue
        # only phases made of the candidate's own elements can compete with it
        others = [p for p in rows if p["formula"] != r["formula"] and set(p["x"]) <= set(r["x"])]
        if len(r["x"]) > 4: raise ValueError(f"{r['formula']} has {len(r['x'])} elements; this exact search handles up to 4")
        if len(others) > max_phases: raise ValueError(f"{len(others)} competing phases for {r['formula']}; the exact search handles up to {max_phases} (trim to this chemical space)")
        h = hull_energy(r["x"], others, sorted(r["x"]))
        ef = e_form(r, ref)
        if h is None: eah, dec = 0.0, []   # an element, or a corner with nothing below it
        else: eah, dec = r["e"] - h[0], h[1]
        eah = max(eah, 0.0) if eah > -1e-9 else eah   # negative means the candidate is below every other mixture: it IS on the hull
        on = eah <= 1e-9
        res.append({"formula": r["formula"], "formation_energy_eV_atom": round(ef, 6), "e_above_hull_eV": round(max(eah, 0.0), 6), "on_hull": on,
                    "stable_within_tol": max(eah, 0.0) <= tol, "decomposes_to": " + ".join(f"{f}x{w:g}" for f, w in dec) if not on else ""})
    if out: write(out, res)
    return {"tolerance_eV_atom": tol, "elements": elements, "phases_used": [r["formula"] for r in rows], "n_phases": len(rows),
            "stable_within_tol": [r["formula"] for r in res if r["stable_within_tol"]], "results": res,
            "caveat": "the hull is only as complete as phases.csv; a missing competing phase makes candidates look more stable"}


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("formation"); s.add_argument("csv"); s.add_argument("--out")
    s = sub.add_parser("hull"); s.add_argument("csv"); s.add_argument("--candidates", help="comma-separated formulas to report (default: every row)"); s.add_argument("--tol", type=float, default=0.05); s.add_argument("--out")
    a = ap.parse_args()
    o = formation(a.csv, a.out) if a.cmd == "formation" else hull(a.csv, a.candidates.split(",") if a.candidates else None, a.tol, a.out)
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
