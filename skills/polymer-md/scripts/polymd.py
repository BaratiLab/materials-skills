#!/usr/bin/env python3
"""Amorphous-polymer MD bookkeeping (PolyJarvis): cell size, convergence gate, glass transition, bulk modulus, grading against references.

  box        python polymd.py box --unit-mass 104.15 --units 40 --chains 10 --density 1.05 [--build-density 0.3]   cell edge for a target density (and a low build density)
  converge   python polymd.py converge thermo.csv --col density [--window 0.5 --tol 0.005]                          drift and block-average gate on the last part of a run
  tg         python polymd.py tg cooling.csv --t T --y density                                                    bilinear (hinge) fit: Tg, glassy and rubbery expansion, bootstrap interval
  modulus    python polymd.py modulus npt.csv --volume vol --temp 300   |   modulus pv.csv --volume vol --pressure press
                                                                                                                 bulk modulus from NPT volume fluctuations or a pressure-volume scan
  grade      python polymd.py grade --polymer aPS --density 1.02 --tg 385                                         compare with handbook references within stated tolerances
  references python polymd.py references                                                                         the reference table and where it comes from

Units: g/mol, g/cm3, K, A^3, atm or bar as stated per command; moduli in GPa. Standard library only.
"""
import argparse, csv, json, math, random, statistics as st, sys

NA = 6.02214076e23; KB = 1.380649e-23
# Handbook-level values for amorphous polymers (density at ~298 K, Tg by DSC). Ranges in the literature are wide; check a primary source before grading a paper.
REF = {"PE": {"name": "polyethylene (amorphous)", "density": 0.855, "tg": 195.0, "note": "amorphous PE density by extrapolation; reported Tg spans ~150-250 K"},
       "aPS": {"name": "atactic polystyrene", "density": 1.05, "tg": 373.0},
       "sPVC": {"name": "poly(vinyl chloride)", "density": 1.39, "tg": 354.0},
       "PLLA": {"name": "poly(L-lactic acid), amorphous", "density": 1.25, "tg": 333.0},
       "PEG": {"name": "poly(ethylene glycol / oxide), amorphous", "density": 1.12, "tg": 206.0},
       "PEEK": {"name": "poly(ether ether ketone), amorphous", "density": 1.26, "tg": 416.0},
       "PSU": {"name": "bisphenol-A polysulfone", "density": 1.24, "tg": 458.0}}
TOL = {"density_rel": 0.05, "tg_K": 30.0, "modulus_rel": 0.30}   # this skill's defaults; set your own acceptance criteria and report them


def col(path, name):
    rows = list(csv.DictReader(open(path)))
    if not rows: raise ValueError(f"empty CSV {path}")
    if name not in rows[0]: raise ValueError(f"column '{name}' not in {path}; columns: {', '.join(rows[0])}")
    return [float(r[name]) for r in rows if r[name] not in ("", None)]


def box(unit_mass, units, chains, density, build_density=None, atoms_per_unit=None):
    if min(unit_mass, units, chains, density) <= 0: raise ValueError("all inputs must be positive")
    m = unit_mass * units * chains                      # g/mol (end groups ignored)
    vol = m / NA / density * 1e24                       # A^3
    o = {"total_mass_g_mol": round(m, 2), "volume_A3": round(vol, 1), "edge_A": round(vol ** (1 / 3), 3), "chains": chains, "units_per_chain": units}
    if atoms_per_unit: o["atoms"] = int(atoms_per_unit * units * chains)
    if build_density:
        vb = m / NA / build_density * 1e24; o["build_edge_A"] = round(vb ** (1 / 3), 3); o["build_density"] = build_density
        o["note"] = "build loosely, then compress and anneal (e.g. a 21-step style compression/decompression) before production"
    o["check"] = "edge must exceed twice the cutoff (2 x 12 A = 24 A is typical); chains should not span the box (end-to-end distance < edge)"
    o["edge_ok_for_12A_cutoff"] = o["edge_A"] > 24.0
    return o


def linfit(x, y):
    mx, my = st.fmean(x), st.fmean(y); sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0: raise ValueError("x has no spread")
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx; return my - b * mx, b


def converge(vals, window=0.5, tol=0.005, blocks=5):
    n = len(vals); w = vals[int(n * (1 - window)):]
    if len(w) < 2 * blocks: raise ValueError(f"need at least {2 * blocks} points in the window; have {len(w)}")
    mean = st.fmean(w); a, b = linfit(list(range(len(w))), w); drift = b * len(w)
    size = len(w) // blocks; bm = [st.fmean(w[i * size:(i + 1) * size]) for i in range(blocks)]; se = st.stdev(bm) / math.sqrt(blocks)
    ok_drift = abs(drift) <= tol * abs(mean); ok_se = se <= tol * abs(mean)
    return {"n_window": len(w), "mean": round(mean, 6), "drift_over_window": round(drift, 6), "drift_rel": round(drift / mean, 6) if mean else None, "block_means": [round(x, 6) for x in bm],
            "block_se": round(se, 6), "converged": ok_drift and ok_se, "fails": [m for m, ok in (("drift", ok_drift), ("block error", ok_se)) if not ok],
            "rule": f"|drift over the last {int(window * 100)}%| and the block standard error both within {tol * 100:.2g}% of the mean"}


def hinge(T, y, tg):
    X = [[1.0, t, max(0.0, t - tg)] for t in T]
    # normal equations for 3 parameters
    A = [[sum(r[i] * r[j] for r in X) for j in range(3)] for i in range(3)]; bv = [sum(r[i] * v for r, v in zip(X, y)) for i in range(3)]
    p = solve3(A, bv); sse = sum((p[0] + p[1] * r[1] + p[2] * r[2] - v) ** 2 for r, v in zip(X, y)); return p, sse


def solve3(A, b):
    M = [row[:] + [bb] for row, bb in zip(A, b)]
    for i in range(3):
        piv = max(range(i, 3), key=lambda r: abs(M[r][i]))
        if abs(M[piv][i]) < 1e-14: raise ValueError("degenerate fit; need points on both sides of the transition")
        M[i], M[piv] = M[piv], M[i]
        for r in range(3):
            if r != i:
                f = M[r][i] / M[i][i]; M[r] = [a - f * c for a, c in zip(M[r], M[i])]
    return [M[i][3] / M[i][i] for i in range(3)]


def tg_fit(T, y, boot=200, seed=0, min_side=3):
    if len(T) < 2 * min_side + 1: raise ValueError(f"need at least {2 * min_side + 1} temperatures")
    order = sorted(range(len(T)), key=lambda i: T[i]); T = [T[i] for i in order]; y = [y[i] for i in order]
    def best(T, y):
        lo, hi = T[min_side - 1], T[-min_side]; grid = [lo + (hi - lo) * k / 400 for k in range(401)]
        return min(((tg,) + hinge(T, y, tg) for tg in grid), key=lambda r: r[2])
    tg, p, sse = best(T, y)
    resid = [v - (p[0] + p[1] * t + p[2] * max(0, t - tg)) for t, v in zip(T, y)]; fit = [v - r for v, r in zip(y, resid)]
    rng = random.Random(seed); bs = []
    for _ in range(boot):
        yb = [f + rng.choice(resid) for f in fit]
        try: bs.append(best(T, yb)[0])
        except ValueError: pass
    bs.sort(); lo, hi = bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]
    yg = p[0] + p[1] * tg; slope_g, slope_r = p[1], p[1] + p[2]
    a1, b1 = linfit(T, y); sse1 = sum((a1 + b1 * t - v) ** 2 for t, v in zip(T, y))
    return {"tg_K": round(tg, 1), "tg_95ci_K": [round(lo, 1), round(hi, 1)], "slope_glassy": round(slope_g, 8), "slope_rubbery": round(slope_r, 8),
            "expansion_glassy_per_K": round(-slope_g / yg, 8), "expansion_rubbery_per_K": round(-slope_r / yg, 8), "sse_hinge": sse, "sse_single_line": sse1,
            "hinge_improves_fit": sse < 0.5 * sse1, "slope_ratio_rubbery_over_glassy": round(slope_r / slope_g, 3) if slope_g else None,
            "note": "for density, slopes are negative and the rubbery slope is steeper; MD cooling rates (1e9-1e11 K/s) raise Tg by ~10-30 K over DSC"}


def modulus(V, T=None, P=None, p_unit="atm"):
    if P is None:
        if T is None: raise ValueError("give --temp for fluctuations or --pressure for a P-V scan")
        m = st.fmean(V); var = st.pvariance(V)
        k = KB * T * m / var / 1e-30 / 1e9; return {"method": "NPT volume fluctuations K = kB T <V> / var(V)", "bulk_modulus_GPa": round(k, 3), "mean_volume_A3": round(m, 2), "n": len(V),
                                                     "note": "needs a long, equilibrated NPT run with a barostat that samples the right ensemble (not Berendsen)"}
    f = {"atm": 101325.0, "bar": 1e5, "MPa": 1e6, "GPa": 1e9}[p_unit]; a, b = linfit(V, P)
    return {"method": "pressure-volume scan K = -V dP/dV", "bulk_modulus_GPa": round(-st.fmean(V) * b * f / 1e9, 3), "n": len(V), "pressure_unit": p_unit}


def grade(polymer, density=None, tg=None, modulus_gpa=None, ref_modulus=None, tol=None):
    if polymer not in REF: raise ValueError(f"unknown polymer '{polymer}'; known: {', '.join(REF)}")
    tol = {**TOL, **(tol or {})}; r = REF[polymer]; out = {"polymer": r["name"], "tolerances": tol, "comparisons": []}
    if density is not None: e = density / r["density"] - 1; out["comparisons"].append({"property": "density", "md": density, "ref": r["density"], "rel_error": round(e, 4), "pass": abs(e) <= tol["density_rel"]})
    if tg is not None: e = tg - r["tg"]; out["comparisons"].append({"property": "Tg_K", "md": tg, "ref": r["tg"], "error_K": round(e, 1), "pass": abs(e) <= tol["tg_K"]})
    if modulus_gpa is not None:
        if ref_modulus is None: raise ValueError("give --ref-modulus (GPa) with its source; no modulus reference ships with the skill")
        e = modulus_gpa / ref_modulus - 1; out["comparisons"].append({"property": "bulk_modulus", "md": modulus_gpa, "ref": ref_modulus, "rel_error": round(e, 4), "pass": abs(e) <= tol["modulus_rel"]})
    out["passed"] = sum(c["pass"] for c in out["comparisons"]); out["graded"] = len(out["comparisons"]); out["ref_note"] = r.get("note", "handbook value")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("box"); s.add_argument("--unit-mass", type=float, required=True); s.add_argument("--units", type=int, required=True); s.add_argument("--chains", type=int, required=True)
    s.add_argument("--density", type=float, required=True); s.add_argument("--build-density", type=float); s.add_argument("--atoms-per-unit", type=int)
    s = sub.add_parser("converge"); s.add_argument("csv"); s.add_argument("--col", required=True); s.add_argument("--window", type=float, default=0.5); s.add_argument("--tol", type=float, default=0.005); s.add_argument("--blocks", type=int, default=5)
    s = sub.add_parser("tg"); s.add_argument("csv"); s.add_argument("--t", default="T"); s.add_argument("--y", default="density"); s.add_argument("--boot", type=int, default=200)
    s = sub.add_parser("modulus"); s.add_argument("csv"); s.add_argument("--volume", required=True); s.add_argument("--temp", type=float); s.add_argument("--pressure"); s.add_argument("--p-unit", default="atm")
    s = sub.add_parser("grade"); s.add_argument("--polymer", required=True); s.add_argument("--density", type=float); s.add_argument("--tg", type=float); s.add_argument("--modulus", type=float); s.add_argument("--ref-modulus", type=float)
    s.add_argument("--tol-density", type=float); s.add_argument("--tol-tg", type=float); s.add_argument("--tol-modulus", type=float)
    sub.add_parser("references")
    a = ap.parse_args()
    if a.cmd == "box": o = box(a.unit_mass, a.units, a.chains, a.density, a.build_density, a.atoms_per_unit)
    elif a.cmd == "converge": o = converge(col(a.csv, a.col), a.window, a.tol, a.blocks)
    elif a.cmd == "tg": o = tg_fit(col(a.csv, a.t), col(a.csv, a.y), a.boot)
    elif a.cmd == "modulus": o = modulus(col(a.csv, a.volume), a.temp, col(a.csv, a.pressure) if a.pressure else None, a.p_unit)
    elif a.cmd == "grade":
        t = {k: v for k, v in (("density_rel", a.tol_density), ("tg_K", a.tol_tg), ("modulus_rel", a.tol_modulus)) if v is not None}
        o = grade(a.polymer, a.density, a.tg, a.modulus, a.ref_modulus, t)
    else: o = {"references": REF, "default_tolerances": TOL, "source": "handbook-level values (Polymer Handbook / Mark, Physical Properties of Polymers Handbook); verify before publication"}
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
