#!/usr/bin/env python3
"""Machine-learned force fields beyond force error: accuracy, MD stability, energy drift, structure (RDF) and force smoothness.

  errors     python mlffmd.py errors preds.npz                              energy MAE per atom, force MAE, force-direction cosine (keys E_true E_pred F_true F_pred)
  stability  python mlffmd.py stability traj.xyz --dt-fs 0.5 [--threshold 0.5]
                                                                            bond-length deviation per frame; time of collapse (first frame with a bond off by > threshold A)
  drift      python mlffmd.py drift nve.csv --time t_ps --energy etot_eV --atoms 21
                                                                            NVE total-energy drift (meV/atom/ps) and fluctuation
  rdf        python mlffmd.py rdf ref.xyz test.xyz [--rmax 6 --bins 120]    radial distribution functions of two trajectories and their mean absolute difference
  smoothness python mlffmd.py smoothness structure.cif --calc emt [--delta 0.01 --samples 20]
                                                                            |dF|/|dx| for small random displacements: the local force 'stiffness' and its spread

Trajectories: anything ase reads (extxyz, LAMMPS dump, traj) or an .npz with `positions` (frames, atoms, 3), optional `cell` (3, 3) and `symbols`. numpy; ase for file trajectories and smoothness.
"""
import argparse, csv, json, math, sys

COV = {"H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "F": 0.57, "S": 1.05, "P": 1.07, "Cl": 1.02, "Si": 1.11}


def need_np():
    try: import numpy as np; return np
    except ImportError: raise ValueError("numpy is required: pip install numpy")


def load_traj(path):
    np = need_np()
    if path.endswith(".npz"):
        d = np.load(path, allow_pickle=False); pos = np.asarray(d["positions"], float)
        cell = np.asarray(d["cell"], float) if "cell" in d.files else None; sym = [str(s) for s in d["symbols"]] if "symbols" in d.files else None
        return pos, cell, sym
    try: from ase.io import read
    except ImportError: raise ValueError("reading trajectory files needs ase (or pass an .npz)")
    fr = read(path, ":"); pos = np.array([a.positions for a in fr]); a0 = fr[0]
    return pos, (a0.cell.array if a0.pbc.any() else None), a0.get_chemical_symbols()


def errors(path):
    np = need_np(); d = np.load(path, allow_pickle=False); out = {}
    if "F_true" in d.files:
        Ft, Fp = np.asarray(d["F_true"], float), np.asarray(d["F_pred"], float)
        if Ft.shape != Fp.shape: raise ValueError("F_true and F_pred shapes differ")
        n_atoms = Ft.shape[-2]; out["force_mae_meV_A"] = round(float(np.abs(Ft - Fp).mean() * 1000), 3)
        nt, npd = np.linalg.norm(Ft, axis=-1), np.linalg.norm(Fp, axis=-1); m = (nt > 1e-6) & (npd > 1e-6)
        out["force_cosine_mean"] = round(float(((Ft * Fp).sum(-1)[m] / (nt[m] * npd[m])).mean()), 4)
    if "E_true" in d.files:
        n = int(d["n_atoms"]) if "n_atoms" in d.files else (n_atoms if "F_true" in d.files else 1)
        out["energy_mae_meV_atom"] = round(float(np.abs(np.asarray(d["E_true"]) - np.asarray(d["E_pred"])).mean() / n * 1000), 3)
    if not out: raise ValueError("npz needs E_true/E_pred and/or F_true/F_pred")
    out["note"] = "low force error does not guarantee stable MD (Beyond Force Metrics); run `stability` and `rdf` too"
    return out


def bonds_of(x0, sym, cell=None, scale=1.2):
    np = need_np(); n = len(x0); pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            d = mic(x0[j] - x0[i], cell)
            ri, rj = COV.get(sym[i], 1.2) if sym else 0.75, COV.get(sym[j], 1.2) if sym else 0.75
            if np.linalg.norm(d) < scale * (ri + rj): pairs.append((i, j))
    return pairs


def mic(d, cell):
    if cell is None: return d
    np = need_np(); inv = np.linalg.inv(cell); f = d @ inv; f -= np.round(f); return f @ cell


def stability(pos, sym=None, cell=None, dt_fs=1.0, stride=1, threshold=0.5):
    np = need_np(); x0 = pos[0]; pairs = bonds_of(x0, sym, cell)
    if not pairs: raise ValueError("no bonds found in the first frame")
    I, J = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
    def blen(x):
        d = x[J] - x[I]
        if cell is not None: inv = np.linalg.inv(cell); f = d @ inv; f -= np.round(f); d = f @ cell
        return np.linalg.norm(d, axis=-1)
    b0 = blen(x0); dev = np.array([np.abs(blen(x) - b0).max() for x in pos])
    bad = np.where(dev > threshold)[0]; first = int(bad[0]) if len(bad) else None
    t = lambda k: round(k * dt_fs * stride / 1000, 4)
    return {"frames": len(pos), "bonds": len(pairs), "threshold_A": threshold, "max_deviation_A": round(float(dev.max()), 4), "stable": first is None,
            "collapse_frame": first, "collapse_time_ps": t(first) if first is not None else None, "simulated_time_ps": t(len(pos) - 1),
            "criterion": "first frame where any bond present at t=0 deviates by more than the threshold (0.5 A, as in MD17 stability studies); bonds from 1.2 x covalent radii in frame 0"}


def drift(t, e, n_atoms):
    np = need_np(); t, e = np.asarray(t, float), np.asarray(e, float)
    if len(t) < 3: raise ValueError("need at least 3 points")
    b = np.polyfit(t, e, 1)[0]; resid = e - np.polyval(np.polyfit(t, e, 1), t)
    return {"drift_meV_atom_ps": round(float(b / n_atoms * 1000), 4), "fluctuation_meV_atom": round(float(resid.std() / n_atoms * 1000), 4), "span_ps": float(t[-1] - t[0]),
            "note": "NVE only; a drift of order 1 meV/atom/ps or more signals non-conservative forces or too large a time step"}


def rdf(pos, cell=None, rmax=6.0, bins=120):
    np = need_np(); edges = np.linspace(0, rmax, bins + 1); h = np.zeros(bins); n = pos.shape[1]; F = len(pos)
    for x in pos:
        d = x[None, :, :] - x[:, None, :]
        if cell is not None: inv = np.linalg.inv(cell); f = d @ inv; f -= np.round(f); d = f @ cell
        r = np.linalg.norm(d, axis=-1)[np.triu_indices(n, 1)]; h += np.histogram(r, edges)[0]
    shell = 4 / 3 * math.pi * (edges[1:] ** 3 - edges[:-1] ** 3)
    if cell is not None: rho = n / abs(np.linalg.det(cell)); g = 2 * h / F / n / (rho * shell)
    else: g = h / F / h.sum() * bins if h.sum() else h       # non-periodic: normalised pair-distance histogram
    return 0.5 * (edges[1:] + edges[:-1]), g


def rdf_compare(a, b, rmax=6.0, bins=120):
    np = need_np(); (pa, ca, _), (pb, cb, _) = a, b
    r, ga = rdf(pa, ca, rmax, bins); _, gb = rdf(pb, cb, rmax, bins)
    return {"rmax_A": rmax, "bins": bins, "rdf_mae": round(float(np.abs(ga - gb).mean()), 5), "first_peak_A": [round(float(r[np.argmax(ga)]), 3), round(float(r[np.argmax(gb)]), 3)],
            "periodic": ca is not None, "note": "compare against a reference trajectory from the training method (DFT/AIMD) at the same T and density"}


def smoothness(path, calc="emt", delta=0.01, samples=20, seed=0):
    np = need_np()
    try:
        from ase.io import read
    except ImportError: raise ValueError("smoothness needs ase")
    a = read(path)
    if calc == "emt": from ase.calculators.emt import EMT; a.calc = EMT()
    elif calc == "mace-mp":
        try: from mace.calculators import mace_mp; a.calc = mace_mp(model="medium", default_dtype="float64")
        except ImportError: raise ValueError("mace-mp needs mace-torch")
    else: raise ValueError("calc is emt or mace-mp")
    f0 = a.get_forces().copy(); x0 = a.positions.copy(); rng = np.random.default_rng(seed); ratios = []
    for _ in range(samples):
        d = rng.normal(size=x0.shape); d *= delta / np.linalg.norm(d) * math.sqrt(len(a)); a.positions = x0 + d
        ratios.append(float(np.linalg.norm(a.get_forces() - f0) / np.linalg.norm(d)))
    a.positions = x0; r = np.array(ratios)
    return {"calculator": calc, "delta_A_rms": delta, "samples": samples, "dF_dx_mean_eV_A2": round(float(r.mean()), 4), "dF_dx_cv": round(float(r.std() / r.mean()), 4),
            "note": "compare two force fields on the same structures: a larger or more variable |dF|/|dx| at fixed accuracy means rougher forces (Beyond Force Metrics)"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("errors").add_argument("npz")
    s = sub.add_parser("stability"); s.add_argument("traj"); s.add_argument("--dt-fs", type=float, default=1.0); s.add_argument("--stride", type=int, default=1); s.add_argument("--threshold", type=float, default=0.5)
    s = sub.add_parser("drift"); s.add_argument("csv"); s.add_argument("--time", required=True); s.add_argument("--energy", required=True); s.add_argument("--atoms", type=int, required=True)
    s = sub.add_parser("rdf"); s.add_argument("ref"); s.add_argument("test"); s.add_argument("--rmax", type=float, default=6.0); s.add_argument("--bins", type=int, default=120)
    s = sub.add_parser("smoothness"); s.add_argument("structure"); s.add_argument("--calc", default="emt"); s.add_argument("--delta", type=float, default=0.01); s.add_argument("--samples", type=int, default=20)
    a = ap.parse_args()
    if a.cmd == "errors": o = errors(a.npz)
    elif a.cmd == "stability": p, c, sy = load_traj(a.traj); o = stability(p, sy, c, a.dt_fs, a.stride, a.threshold)
    elif a.cmd == "drift":
        rows = list(csv.DictReader(open(a.csv))); o = drift([float(r[a.time]) for r in rows], [float(r[a.energy]) for r in rows], a.atoms)
    elif a.cmd == "rdf": o = rdf_compare(load_traj(a.ref), load_traj(a.test), a.rmax, a.bins)
    else: o = smoothness(a.structure, a.calc, a.delta, a.samples)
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
