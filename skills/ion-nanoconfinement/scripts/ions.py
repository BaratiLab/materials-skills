#!/usr/bin/env python3
"""Ions under nanoconfinement: Debye length, Poisson-Boltzmann profiles in a charged slit, MD concentration profiles as distributions, and profile comparison.

  debye    python ions.py debye --conc 0.5 [--valence 1 --eps 78.4 --temp 298.15]          Debye length (nm) of a symmetric z:z electrolyte
  pb       python ions.py pb --conc 0.5 --sigma -0.05 --width 3 [--valence 1] [--out pb.csv]   nonlinear PB in a slit with both walls at sigma (C/m2): potential and ion profiles
  profile  python ions.py profile ions.csv --z z_A --width 30 --area 900 --frames 1000 [--bin 0.2] [--out prof.csv]
                                                                                       MD ion positions across the channel -> concentration (M), probability, wall peaks
  compare  python ions.py compare ref.csv pred.csv --col prob                          MAE, KL and Jensen-Shannon divergence between two profiles on the same bins

numpy. Continuum PB ignores ion size, water layering and specific adsorption; below ~1-2 nm channels MD (or a surrogate trained on MD, as IonNet) is needed.
"""
import argparse, csv, json, math, sys

E = 1.602176634e-19; KB = 1.380649e-23; NA = 6.02214076e23; EPS0 = 8.8541878128e-12


def need():
    try: import numpy as np; return np
    except ImportError: raise ValueError("numpy is required")


def debye(conc, z=1, eps=78.4, T=298.15):
    if conc <= 0: raise ValueError("concentration must be positive")
    n = conc * 1000 * NA; lam = math.sqrt(eps * EPS0 * KB * T / (2 * n * (z * E) ** 2))
    return {"debye_length_nm": round(lam * 1e9, 5), "conc_M": conc, "valence": z, "eps_r": eps, "T_K": T, "bjerrum_length_nm": round(E ** 2 / (4 * math.pi * eps * EPS0 * KB * T) * 1e9, 4)}


def pb(conc, sigma, width_nm, z=1, eps=78.4, T=298.15, n=401, iters=200):
    """Symmetric slit, walls at x=0 and x=W with surface charge sigma; solve on [0, W/2] with phi'(0) = -sigma/eps and phi'(W/2) = 0 (Newton, finite differences)."""
    np = need(); kT = KB * T; n0 = conc * 1000 * NA; e = z * E; epsv = eps * EPS0
    L = width_nm * 1e-9 / 2; x = np.linspace(0, L, n); h = x[1] - x[0]; u = np.zeros(n)   # u = z e phi / kT
    a = 2 * n0 * e ** 2 / (epsv * kT)                                                       # = 1/lambda_D^2
    g = -sigma * e / (epsv * kT)                                                            # u'(0)
    for _ in range(iters):
        F = np.zeros(n); Jd = np.zeros(n); Jl = np.zeros(n); Ju = np.zeros(n)
        F[1:-1] = (u[2:] - 2 * u[1:-1] + u[:-2]) / h ** 2 - a * np.sinh(u[1:-1]); Jd[1:-1] = -2 / h ** 2 - a * np.cosh(u[1:-1]); Jl[1:-1] = 1 / h ** 2; Ju[1:-1] = 1 / h ** 2
        # ghost-node Neumann conditions
        F[0] = (2 * u[1] - 2 * u[0] - 2 * h * g) / h ** 2 - a * np.sinh(u[0]); Jd[0] = -2 / h ** 2 - a * np.cosh(u[0]); Ju[0] = 2 / h ** 2
        F[-1] = (2 * u[-2] - 2 * u[-1]) / h ** 2 - a * np.sinh(u[-1]); Jd[-1] = -2 / h ** 2 - a * np.cosh(u[-1]); Jl[-1] = 2 / h ** 2
        J = np.diag(Jd) + np.diag(Ju[:-1], 1) + np.diag(Jl[1:], -1); du = np.linalg.solve(J, -F); u += du
        if np.abs(du).max() < 1e-10: break
    else: raise ValueError("Newton did not converge; reduce |sigma| or refine the grid")
    phi = u * kT / e; cpos = conc * np.exp(-u); cneg = conc * np.exp(u)
    lam = 1 / math.sqrt(a); grahame = 2 * kT / e * math.asinh(sigma * lam / (2 * epsv * kT / e))   # single-wall Gouy-Chapman surface potential
    surplus = getattr(np, "trapezoid", getattr(np, "trapz", None))(cpos - cneg, x) * 1000 * NA * z * E   # C/m2 per half channel; must balance -sigma
    return {"x_nm": (x * 1e9).round(5).tolist(), "phi_mV": (phi * 1000).round(5).tolist(), "c_counter_M" if sigma < 0 else "c_cation_M": cpos.round(6).tolist(), "c_anion_M": cneg.round(6).tolist(),
            "summary": {"debye_length_nm": round(lam * 1e9, 4), "wall_potential_mV": round(float(phi[0]) * 1000, 3), "midplane_potential_mV": round(float(phi[-1]) * 1000, 3),
                        "gouy_chapman_single_wall_mV": round(grahame * 1000, 3), "electroneutrality_residual": round(float(surplus + sigma) / abs(sigma), 6) if sigma else 0.0,
                        "overlapping_double_layers": width_nm < 4 * lam * 1e9}}


def profile(z, width, area_A2, frames, bins=0.2):
    np = need(); z = np.asarray(z, float)
    if z.min() < 0 or z.max() > width: raise ValueError("ion positions must lie in [0, width] (shift the wall to 0)")
    edges = np.arange(0, width + bins / 2, bins); h, _ = np.histogram(z, edges); vol_L = area_A2 * bins * 1e-27   # A3 -> L
    conc = h / frames / NA / vol_L; prob = h / h.sum(); mid = 0.5 * (edges[1:] + edges[:-1])
    pk = int(np.argmax(prob[: len(prob) // 2]))
    return mid, conc, prob, {"bins": len(mid), "bin_A": bins, "mean_conc_M": round(float(conc.mean()), 5), "ions_per_frame": round(len(z) / frames, 3),
                             "first_peak_from_wall_A": round(float(mid[pk]), 3), "peak_over_mean": round(float(conc[pk] / conc.mean()), 3),
                             "depleted_within_A": round(float(mid[np.argmax(prob > 0.1 * prob.max())]), 3),
                             "note": "IonNet models the profile as a probability distribution over bins; keep the bin width fixed when comparing"}


def compare(p, q):
    np = need(); p, q = np.asarray(p, float), np.asarray(q, float)
    if p.shape != q.shape: raise ValueError("profiles must share bins")
    p, q = p / p.sum(), q / q.sum(); eps = 1e-12; m = 0.5 * (p + q)
    kl = float(np.sum(p * np.log((p + eps) / (q + eps)))); js = 0.5 * float(np.sum(p * np.log((p + eps) / (m + eps)))) + 0.5 * float(np.sum(q * np.log((q + eps) / (m + eps))))
    return {"mae_prob": round(float(np.abs(p - q).mean()), 6), "kl_ref_pred": round(kl, 6), "js_divergence": round(js, 6), "bins": len(p)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("debye"); s.add_argument("--conc", type=float, required=True); s.add_argument("--valence", type=int, default=1); s.add_argument("--eps", type=float, default=78.4); s.add_argument("--temp", type=float, default=298.15)
    s = sub.add_parser("pb"); s.add_argument("--conc", type=float, required=True); s.add_argument("--sigma", type=float, required=True); s.add_argument("--width", type=float, required=True)
    s.add_argument("--valence", type=int, default=1); s.add_argument("--eps", type=float, default=78.4); s.add_argument("--temp", type=float, default=298.15); s.add_argument("--out")
    s = sub.add_parser("profile"); s.add_argument("csv"); s.add_argument("--z", default="z_A"); s.add_argument("--width", type=float, required=True); s.add_argument("--area", type=float, required=True)
    s.add_argument("--frames", type=int, required=True); s.add_argument("--bin", type=float, default=0.2); s.add_argument("--out")
    s = sub.add_parser("compare"); s.add_argument("ref"); s.add_argument("pred"); s.add_argument("--col", default="prob")
    a = ap.parse_args()
    if a.cmd == "debye": o = debye(a.conc, a.valence, a.eps, a.temp)
    elif a.cmd == "pb":
        r = pb(a.conc, a.sigma, a.width, a.valence, a.eps, a.temp); o = r["summary"]
        if a.out:
            keys = [k for k in r if k != "summary"]
            with open(a.out, "w", newline="") as f:
                w = csv.writer(f); w.writerow(keys); w.writerows(zip(*[r[k] for k in keys]))
            o["out"] = a.out
    elif a.cmd == "profile":
        rows = list(csv.DictReader(open(a.csv))); mid, c, p, o = profile([float(r[a.z]) for r in rows], a.width, a.area, a.frames, a.bin)
        if a.out:
            with open(a.out, "w", newline="") as f:
                w = csv.writer(f); w.writerow(["z_A", "conc_M", "prob"]); w.writerows(zip(mid.round(4), c.round(6), p.round(8)))
            o["out"] = a.out
    else:
        col = lambda path: [float(r[a.col]) for r in csv.DictReader(open(path))]
        o = compare(col(a.ref), col(a.pred))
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
