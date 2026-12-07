#!/usr/bin/env python3
"""Phase segregation of a binary mixture (Cahn-Hilliard): spinodal check, simulation, morphology statistics, coarsening exponent, and comparison of predicted and simulated fields.

  spinodal  python phase.py spinodal --c0 0.2                          inside the spinodal (unstable) or not, for f(c) = (c^2 - 1)^2 / 4
  simulate  python phase.py simulate --n 128 --c0 0.0 --steps 4000 --dt 0.05 --snap 200 --seed 0 --out run.npz
                                                                       semi-implicit spectral Cahn-Hilliard (mobility 1, kappa 1), snapshots saved
  analyze   python phase.py analyze run.npz [--frame -1]               phase fraction, interface length, structure-factor length scale, free energy, mass conservation
  coarsen   python phase.py coarsen run.npz [--from 0.3]               L(t) ~ t^alpha fit over late times (Lifshitz-Slyozov alpha = 1/3)
  compare   python phase.py compare truth.npz pred.npz                 relative error of area fraction, perimeter and free energy, and pixel agreement

Fields are periodic 2D arrays of c in [-1, 1] (the two phases at -1 and +1). numpy.
"""
import argparse, json, math, sys


def np_():
    try: import numpy as np; return np
    except ImportError: raise ValueError("numpy is required")


def spinodal(c0):
    f2 = 3 * c0 ** 2 - 1; s = 1 / math.sqrt(3)
    return {"c0": c0, "f''(c0)": round(f2, 6), "inside_spinodal": f2 < 0, "spinodal_c": [-round(s, 6), round(s, 6)], "binodal_c": [-1.0, 1.0],
            "regime": "spinodal decomposition (spontaneous)" if f2 < 0 else ("metastable: needs nucleation" if abs(c0) < 1 else "single phase"),
            "phase_fraction_at_equilibrium": round((1 + c0) / 2, 6) if abs(c0) < 1 else None}


def simulate(n=128, c0=0.0, steps=4000, dt=0.05, kappa=1.0, noise=0.05, snap=200, seed=0):
    np = np_(); rng = np.random.default_rng(seed); c = c0 + noise * rng.standard_normal((n, n))
    k = 2 * np.pi * np.fft.fftfreq(n, d=1.0); k2 = k[:, None] ** 2 + k[None, :] ** 2; k4 = k2 ** 2
    frames, times = [c.copy()], [0.0]; chat = np.fft.fft2(c)
    for s in range(1, steps + 1):
        mu_nl = np.fft.fft2(c ** 3 - c)                                 # f'(c) = c^3 - c
        chat = (chat - dt * k2 * mu_nl) / (1 + dt * kappa * k4); c = np.real(np.fft.ifft2(chat))
        if s % snap == 0: frames.append(c.copy()); times.append(s * dt)
    return np.array(frames), np.array(times)


def stats(c, kappa=1.0):
    np = np_(); n = c.shape[0]; ph = c > 0
    perim = int(np.sum(ph != np.roll(ph, 1, 0)) + np.sum(ph != np.roll(ph, 1, 1)))
    S = np.abs(np.fft.fft2(c - c.mean())) ** 2; k = 2 * np.pi * np.fft.fftfreq(n); km = np.sqrt(k[:, None] ** 2 + k[None, :] ** 2); S[0, 0] = 0
    kbar = float((km * S).sum() / S.sum()) if S.sum() > 0 else float("nan")
    gx, gy = (np.roll(c, -1, 0) - np.roll(c, 1, 0)) / 2, (np.roll(c, -1, 1) - np.roll(c, 1, 1)) / 2
    F = float(((c ** 2 - 1) ** 2 / 4 + kappa / 2 * (gx ** 2 + gy ** 2)).sum())
    return {"mean_c": float(c.mean()), "area_fraction_plus": float(ph.mean()), "interface_length": perim, "length_scale": 2 * math.pi / kbar if kbar > 0 else None, "free_energy": F,
            "c_range": [float(c.min()), float(c.max())]}


def analyze(path, frame=-1):
    np = np_(); d = np.load(path, allow_pickle=False); f = d["frames"]; s = stats(f[frame]); s0 = float(f[0].mean())
    s.update({"frame": int(frame % len(f)), "time": float(d["times"][frame]), "mass_drift": abs(s["mean_c"] - s0), "mass_conserved": abs(s["mean_c"] - s0) < 1e-8,
              "separated": s["c_range"][1] > 0.8 and s["c_range"][0] < -0.8})
    return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in s.items()}


def coarsen(path, start=0.3):
    np = np_(); d = np.load(path, allow_pickle=False); f, t = d["frames"], d["times"]
    L = np.array([stats(x)["length_scale"] or np.nan for x in f]); m = (t >= start * t[-1]) & (t > 0) & np.isfinite(L)
    if m.sum() < 3: raise ValueError("fewer than 3 snapshots in the fit range")
    alpha, b = np.polyfit(np.log(t[m]), np.log(L[m]), 1)
    return {"alpha": round(float(alpha), 4), "expected": "1/3 (Lifshitz-Slyozov, diffusive coarsening)", "fit_times": [float(t[m][0]), float(t[-1])], "L_first_last": [round(float(L[m][0]), 3), round(float(L[m][-1]), 3)],
            "consistent_with_1_3": bool(abs(alpha - 1 / 3) < 0.08), "note": "early times are not in the scaling regime; small boxes saturate when L reaches ~1/4 of the box"}


def compare(a, b):
    np = np_(); A = np.load(a, allow_pickle=False)["frames"][-1] if a.endswith(".npz") else np.load(a); B = np.load(b, allow_pickle=False)["frames"][-1] if b.endswith(".npz") else np.load(b)
    if A.shape != B.shape: raise ValueError("fields differ in shape")
    sa, sb = stats(A), stats(B); rel = lambda k: abs(sb[k] - sa[k]) / abs(sa[k]) if sa[k] else None
    return {"area_fraction_rel_error": round(rel("area_fraction_plus"), 5), "interface_length_rel_error": round(rel("interface_length"), 5), "free_energy_rel_error": round(rel("free_energy"), 5),
            "pixel_agreement": round(float(((A > 0) == (B > 0)).mean()), 5), "mean_c_difference": round(float(sb["mean_c"] - sa["mean_c"]), 6),
            "note": "statistical agreement (fraction, perimeter, energy) is the fair test for a chaotic process; pixel agreement only for the same initial condition"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("spinodal").add_argument("--c0", type=float, required=True)
    s = sub.add_parser("simulate"); s.add_argument("--n", type=int, default=128); s.add_argument("--c0", type=float, default=0.0); s.add_argument("--steps", type=int, default=4000); s.add_argument("--dt", type=float, default=0.05)
    s.add_argument("--kappa", type=float, default=1.0); s.add_argument("--noise", type=float, default=0.05); s.add_argument("--snap", type=int, default=200); s.add_argument("--seed", type=int, default=0); s.add_argument("--out", required=True)
    s = sub.add_parser("analyze"); s.add_argument("npz"); s.add_argument("--frame", type=int, default=-1)
    s = sub.add_parser("coarsen"); s.add_argument("npz"); s.add_argument("--from", dest="start", type=float, default=0.3)
    s = sub.add_parser("compare"); s.add_argument("truth"); s.add_argument("pred")
    a = ap.parse_args()
    if a.cmd == "spinodal": o = spinodal(a.c0)
    elif a.cmd == "simulate":
        np = np_(); f, t = simulate(a.n, a.c0, a.steps, a.dt, a.kappa, a.noise, a.snap, a.seed); np.savez_compressed(a.out, frames=f, times=t)
        o = {"out": a.out, "snapshots": len(f), "final": analyze(a.out)}
    elif a.cmd == "analyze": o = analyze(a.npz, a.frame)
    elif a.cmd == "coarsen": o = coarsen(a.npz, a.start)
    else: o = compare(a.truth, a.pred)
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
