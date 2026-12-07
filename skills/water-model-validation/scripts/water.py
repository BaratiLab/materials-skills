#!/usr/bin/env python3
"""Validate a water model against experiment: density, compressibility, thermal expansion, diffusion (with finite-size correction), heat of vaporization, and a scored comparison.

  reference      python water.py reference                                          experimental water at 298.15 K and 1 bar with sources
  density        python water.py density npt.csv --volume vol --molecules 512        mean density with block error (g/cm3)
  compress       python water.py compress npt.csv --volume vol --temp 298.15         isothermal compressibility from volume fluctuations (1/bar)
  compress-pv    python water.py compress-pv eos.csv --volume vol --pressure p_bar   from a pressure scan, -1/V dV/dP
  expansion      python water.py expansion eos.csv --volume vol --temp T [--at 298.15]   thermal expansion 1/V dV/dT from a temperature scan
  diffusion      python water.py diffusion msd.csv --time t_ps --msd msd_A2 --box 25 [--fit 10 50] [--viscosity 0.89]
                                                                                    D from the MSD slope and the Yeh-Hummer finite-size correction (1e-9 m2/s)
  hvap           python water.py hvap --e-liq -41.5 --e-gas 0.0 --temp 298.15        dHvap = E_gas - E_liq + RT (kJ/mol per molecule energies)
  compare        python water.py compare results.json [--tol density=0.01]           relative errors against the reference with per-property tolerances

Standard library only.
"""
import argparse, csv, json, math, statistics as st, sys

NA = 6.02214076e23; KB = 1.380649e-23; R = 8.314462618e-3; M_H2O = 18.01528
REF = {  # 298.15 K, 1 bar
    "density_g_cm3": {"value": 0.99705, "source": "IAPWS-95 (Wagner and Pruss 2002)"},
    "compressibility_per_bar": {"value": 4.525e-5, "source": "IAPWS-95; Kell 1975"},
    "expansion_per_K": {"value": 2.572e-4, "source": "IAPWS-95; Kell 1975"},
    "diffusion_1e-9_m2_s": {"value": 2.299, "source": "Mills 1973"},
    "hvap_kJ_mol": {"value": 43.99, "source": "NIST / Wagner and Pruss 2002"},
    "dielectric": {"value": 78.4, "source": "Fernandez et al. 1997"},
    "viscosity_mPa_s": {"value": 0.890, "source": "IAPWS 2008"},
    "tmd_K": {"value": 277.13, "source": "temperature of maximum density, Kell 1975"},
}
TOL = {"density_g_cm3": 0.01, "compressibility_per_bar": 0.10, "expansion_per_K": 0.20, "diffusion_1e-9_m2_s": 0.15, "hvap_kJ_mol": 0.03, "dielectric": 0.10, "viscosity_mPa_s": 0.20, "tmd_K": 0.02}


def col(path, k):
    r = list(csv.DictReader(open(path)))
    if not r or k not in r[0]: raise ValueError(f"column '{k}' missing in {path}")
    return [float(x[k]) for x in r]


def block_se(v, blocks=5):
    n = len(v) // blocks
    if n < 2: raise ValueError(f"need at least {2 * blocks} samples")
    m = [st.fmean(v[i * n:(i + 1) * n]) for i in range(blocks)]; return st.stdev(m) / math.sqrt(blocks)


def density(V, n):
    rho = [n * M_H2O / NA / (v * 1e-24) for v in V]
    return {"density_g_cm3": round(st.fmean(rho), 5), "block_se": round(block_se(rho), 5), "n": len(V)}


def compress(V, T):
    m, var = st.fmean(V), st.pvariance(V); k = var / (KB * T * m) * 1e-30 * 1e5      # 1/Pa -> 1/bar
    return {"compressibility_per_bar": k, "method": "var(V) / (kB T <V>)", "n": len(V), "note": "needs long NPT sampling with a correct barostat (not Berendsen)"}


def linfit(x, y):
    mx, my = st.fmean(x), st.fmean(y); sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0: raise ValueError("x has no spread")
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx; return my - b * mx, b


def compress_pv(V, P):
    a, b = linfit(P, V); return {"compressibility_per_bar": -b / st.fmean(V), "method": "-1/V dV/dP (linear fit)", "n": len(V)}


def expansion(V, T, at=298.15):
    if len(V) >= 4:   # quadratic through the points for curvature (water's expansion changes fast with T)
        X = [[1, t - at, (t - at) ** 2] for t in T]
        A = [[sum(r[i] * r[j] for r in X) for j in range(3)] for i in range(3)]; bb = [sum(r[i] * v for r, v in zip(X, V)) for i in range(3)]
        p = gauss(A, bb); return {"expansion_per_K": p[1] / p[0], "at_K": at, "method": "quadratic V(T), alpha = V'/V at T"}
    a, b = linfit(T, V); return {"expansion_per_K": b / (a + b * at), "at_K": at, "method": "linear V(T)"}


def gauss(A, b):
    n = len(b); M = [r[:] + [v] for r, v in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
        if abs(M[i][i]) < 1e-15: raise ValueError("singular fit")
        for r in range(n):
            if r != i: f = M[r][i] / M[i][i]; M[r] = [x - f * y for x, y in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def diffusion(t, msd, box_A=None, fit=None, viscosity=0.890, temp=298.15):
    lo, hi = fit if fit else (0.2 * max(t), 0.8 * max(t)); pts = [(a, b) for a, b in zip(t, msd) if lo <= a <= hi]
    if len(pts) < 3: raise ValueError("fewer than 3 MSD points in the fit window")
    a, b = linfit(*zip(*pts)); D = b / 6 * 1e-20 / 1e-12 / 1e-9         # A2/ps -> 1e-9 m2/s
    o = {"D_pbc_1e-9_m2_s": round(D, 4), "fit_ps": [lo, hi]}
    if box_A:
        xi = 2.837297; corr = KB * temp * xi / (6 * math.pi * viscosity * 1e-3 * box_A * 1e-10) / 1e-9
        o.update({"yeh_hummer_correction": round(corr, 4), "diffusion_1e-9_m2_s": round(D + corr, 4), "viscosity_mPa_s_used": viscosity,
                  "note": "use the model's own viscosity if known; the experimental value is the default"})
    else: o["diffusion_1e-9_m2_s"] = round(D, 4); o["note"] = "no box given: no finite-size correction (underestimates D)"
    return o


def hvap(e_liq, e_gas, temp=298.15):
    return {"hvap_kJ_mol": round(e_gas - e_liq + R * temp, 3), "note": "energies per molecule in kJ/mol; polarizable or fixed-charge models may need a polarization correction (Berendsen et al. 1987)"}


def compare(res, tol=None):
    tol = {**TOL, **(tol or {})}; out = []
    for k, v in res.items():
        if k not in REF: continue
        e = v / REF[k]["value"] - 1; out.append({"property": k, "model": v, "experiment": REF[k]["value"], "rel_error": round(e, 4), "tol": tol[k], "pass": abs(e) <= tol[k]})
    if not out: raise ValueError(f"no known properties; use keys {', '.join(REF)}")
    return {"comparisons": out, "passed": sum(c["pass"] for c in out), "graded": len(out), "worst": max(out, key=lambda c: abs(c["rel_error"]) / c["tol"])["property"],
            "note": "a model fitted to some of these properties must be validated on the others (and on fresh runs)"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("reference")
    s = sub.add_parser("density"); s.add_argument("csv"); s.add_argument("--volume", required=True); s.add_argument("--molecules", type=int, required=True)
    s = sub.add_parser("compress"); s.add_argument("csv"); s.add_argument("--volume", required=True); s.add_argument("--temp", type=float, default=298.15)
    s = sub.add_parser("compress-pv"); s.add_argument("csv"); s.add_argument("--volume", required=True); s.add_argument("--pressure", required=True)
    s = sub.add_parser("expansion"); s.add_argument("csv"); s.add_argument("--volume", required=True); s.add_argument("--temp", required=True); s.add_argument("--at", type=float, default=298.15)
    s = sub.add_parser("diffusion"); s.add_argument("csv"); s.add_argument("--time", required=True); s.add_argument("--msd", required=True); s.add_argument("--box", type=float); s.add_argument("--fit", type=float, nargs=2)
    s.add_argument("--viscosity", type=float, default=0.890); s.add_argument("--temp-K", type=float, default=298.15)
    s = sub.add_parser("hvap"); s.add_argument("--e-liq", type=float, required=True); s.add_argument("--e-gas", type=float, required=True); s.add_argument("--temp", type=float, default=298.15)
    s = sub.add_parser("compare"); s.add_argument("json"); s.add_argument("--tol", action="append", default=[])
    a = ap.parse_args()
    if a.cmd == "reference": o = {"reference_298K_1bar": REF, "default_tolerances": TOL}
    elif a.cmd == "density": o = density(col(a.csv, a.volume), a.molecules)
    elif a.cmd == "compress": o = compress(col(a.csv, a.volume), a.temp)
    elif a.cmd == "compress-pv": o = compress_pv(col(a.csv, a.volume), col(a.csv, a.pressure))
    elif a.cmd == "expansion": o = expansion(col(a.csv, a.volume), col(a.csv, a.temp), a.at)
    elif a.cmd == "diffusion": o = diffusion(col(a.csv, a.time), col(a.csv, a.msd), a.box, a.fit, a.viscosity, a.temp_K)
    elif a.cmd == "hvap": o = hvap(a.e_liq, a.e_gas, a.temp)
    else: o = compare(json.load(open(a.json)), {k: float(v) for k, v in (t.split("=") for t in a.tol)})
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
