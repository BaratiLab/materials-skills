#!/usr/bin/env python3
"""Thermal transport from MD: Green-Kubo, non-equilibrium (NEMD) conductivity, thermal boundary conductance and size extrapolation, with unit conversion.

  green-kubo  python thermal.py green-kubo flux.csv --dt-ps 0.01 --volume 12000 --temp 300 [--dir x] [--corr-ps 20] [--plateau 5 15]
              heat-flux columns Jx Jy Jz as LAMMPS `compute heat/flux` reports them (eV A/ps, not divided by volume); kappa(tau) running integral and plateau, W/m K
  nemd        python thermal.py nemd profile.csv --power-eV-ps 0.5 --area 120 [--fit 0.2 0.8]
              temperature profile (x_A, T_K) and the power added by the hot bath; linear fit over the middle region; kappa = q / |dT/dx|
  tbc         python thermal.py tbc profile.csv --interface 50 --left 20 45 --right 55 80 --power-eV-ps 0.2 --area 120
              temperature jump at an interface from two linear fits; G in MW/m2 K
  size        python thermal.py size sizes.csv --length L_nm --kappa kappa      1/kappa = 1/kappa_inf + A/L (NEMD length dependence)

2D materials: kappa depends on the thickness convention (e.g. 6.15 A per MoS2 layer); state it and use it for the volume or area. Standard library only.
"""
import argparse, csv, json, math, statistics as st, sys

KB_EV = 8.617333262e-5          # eV/K
EV = 1.602176634e-19            # J
GK_TO_SI = EV / (1e-12 * 1e-10) # eV/(ps A K) -> W/(m K) = 1602.18
EVPS_TO_W = EV / 1e-12          # eV/ps -> W


def rows(path):
    r = list(csv.DictReader(open(path)))
    if not r: raise ValueError(f"empty CSV {path}")
    return r


def fl(r, k):
    if k not in r[0]: raise ValueError(f"column '{k}' missing; columns: {', '.join(r[0])}")
    return [float(x[k]) for x in r]


def acf(x, nmax):
    n = len(x); m = st.fmean(x); x = [v - m for v in x]
    return [sum(x[i] * x[i + k] for i in range(n - k)) / (n - k) for k in range(nmax)]


def green_kubo(J, dt_ps, volume, temp, corr_ps=None, plateau=None):
    n = len(J[0])
    nmax = min(n // 2, int(round((corr_ps or n * dt_ps / 10) / dt_ps)))
    if nmax < 10: raise ValueError("series too short for the correlation length; run longer or reduce --corr-ps")
    C = [sum(c) / len(J) for c in zip(*(acf(j, nmax) for j in J))]     # average over chosen directions
    pref = GK_TO_SI / (volume * KB_EV * temp ** 2)
    run, s = [0.0], 0.0
    for k in range(1, nmax):
        s += 0.5 * (C[k - 1] + C[k]) * dt_ps; run.append(s * pref)                    # cumulative trapezoid
    tau = [k * dt_ps for k in range(nmax)]
    a, b = plateau if plateau else (tau[-1] / 2, tau[-1])
    win = [v for t, v in zip(tau, run) if a <= t <= b]
    if len(win) < 2: raise ValueError("plateau window holds fewer than 2 points")
    kappa = st.fmean(win); spread = st.pstdev(win)
    return {"kappa_W_mK": round(kappa, 4), "plateau_ps": [a, b], "plateau_std_W_mK": round(spread, 4), "plateau_flat": spread < 0.1 * abs(kappa) if kappa else False,
            "correlation_ps": tau[-1], "directions": len(J), "kappa_at_tau": [[round(t, 4), round(v, 4)] for t, v in zip(tau[::max(1, nmax // 20)], run[::max(1, nmax // 20)])],
            "conversion": "kappa = V/(kB T^2) int <J(0)J(t)> dt with J = flux/V; 1 eV/(ps A K) = 1602.18 W/m K",
            "note": "average several independent runs; a single Green-Kubo run has large error, and the plateau choice must be reported"}


def linfit(x, y):
    mx, my = st.fmean(x), st.fmean(y); sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0 or len(x) < 2: raise ValueError("need at least two distinct x values in the fit region")
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx; a0 = my - b * mx
    ss = sum((a0 + b * u - v) ** 2 for u, v in zip(x, y)); sst = sum((v - my) ** 2 for v in y)
    return a0, b, (1 - ss / sst) if sst else 1.0


def flux(power_ev_ps=None, area_A2=None, flux_W_m2=None, two_sided=False):
    if flux_W_m2: return flux_W_m2
    if not (power_ev_ps and area_A2): raise ValueError("give --flux-W-m2, or --power-eV-ps and --area")
    q = power_ev_ps * EVPS_TO_W / (area_A2 * 1e-20); return q / 2 if two_sided else q


def nemd(x, T, q, fit=(0.2, 0.8)):
    lo, hi = min(x) + fit[0] * (max(x) - min(x)), min(x) + fit[1] * (max(x) - min(x))
    xs = [(u, v) for u, v in zip(x, T) if lo <= u <= hi]
    a, b, r2 = linfit([u for u, _ in xs], [v for _, v in xs]); grad = abs(b) * 1e10   # K/A -> K/m
    return {"gradient_K_per_A": round(b, 6), "fit_region_A": [round(lo, 3), round(hi, 3)], "r2": round(r2, 4), "flux_W_m2": q, "kappa_W_mK": round(q / grad, 4),
            "linear": r2 > 0.98, "note": "exclude the bath regions and the nonlinear zones next to them; check that kappa does not change when the fit window shrinks"}


def tbc(x, T, interface, left, right, q):
    L = [(u, v) for u, v in zip(x, T) if left[0] <= u <= left[1]]; R = [(u, v) for u, v in zip(x, T) if right[0] <= u <= right[1]]
    a1, b1, r1 = linfit(*zip(*L)); a2, b2, r2 = linfit(*zip(*R)); dT = (a1 + b1 * interface) - (a2 + b2 * interface)
    if abs(dT) < 1e-9: raise ValueError("no temperature jump at the interface")
    G = q / abs(dT)
    return {"delta_T_K": round(dT, 4), "G_MW_m2K": round(G / 1e6, 4), "R_m2K_per_GW": round(1e9 / G, 4), "r2_left_right": [round(r1, 4), round(r2, 4)], "flux_W_m2": q,
            "note": "2D/3D vdW interfaces typically give G below ~20-50 MW/m2 K; values far above that need a check of the jump and the flux"}


def size(L, k):
    a, b, r2 = linfit([1 / v for v in L], [1 / v for v in k])
    if a <= 0: raise ValueError("intercept 1/kappa_inf is not positive; lengths are too short or data too noisy for this extrapolation")
    return {"kappa_inf": round(1 / a, 4), "slope": round(b, 6), "r2": round(r2, 4), "lengths": L,
            "note": "valid when lengths exceed the dominant phonon mean free path range; for materials with very long mean free paths (graphene, MoS2) the plot curves"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("green-kubo"); s.add_argument("csv"); s.add_argument("--dt-ps", type=float, required=True); s.add_argument("--volume", type=float, required=True); s.add_argument("--temp", type=float, required=True)
    s.add_argument("--dir", default="x"); s.add_argument("--corr-ps", type=float); s.add_argument("--plateau", type=float, nargs=2)
    for n in ("nemd", "tbc"):
        s = sub.add_parser(n); s.add_argument("csv"); s.add_argument("--x", default="x_A"); s.add_argument("--t", default="T_K")
        s.add_argument("--power-eV-ps", type=float); s.add_argument("--area", type=float); s.add_argument("--flux-W-m2", type=float); s.add_argument("--two-sided", action="store_true")
        if n == "nemd": s.add_argument("--fit", type=float, nargs=2, default=[0.2, 0.8])
        else: s.add_argument("--interface", type=float, required=True); s.add_argument("--left", type=float, nargs=2, required=True); s.add_argument("--right", type=float, nargs=2, required=True)
    s = sub.add_parser("size"); s.add_argument("csv"); s.add_argument("--length", default="L_nm"); s.add_argument("--kappa", default="kappa")
    a = ap.parse_args(); r = rows(a.csv)
    if a.cmd == "green-kubo":
        dirs = {"x": ["Jx"], "y": ["Jy"], "z": ["Jz"], "xy": ["Jx", "Jy"], "avg": ["Jx", "Jy", "Jz"]}.get(a.dir)
        if not dirs: raise ValueError("--dir is x, y, z, xy (in-plane) or avg")
        o = green_kubo([fl(r, d) for d in dirs], a.dt_ps, a.volume, a.temp, a.corr_ps, a.plateau)
    elif a.cmd == "nemd": o = nemd(fl(r, a.x), fl(r, a.t), flux(a.power_eV_ps, a.area, a.flux_W_m2, a.two_sided), tuple(a.fit))
    elif a.cmd == "tbc": o = tbc(fl(r, a.x), fl(r, a.t), a.interface, a.left, a.right, flux(a.power_eV_ps, a.area, a.flux_W_m2, a.two_sided))
    else: o = size(fl(r, a.length), fl(r, a.kappa))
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
