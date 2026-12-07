#!/usr/bin/env python3
"""Relax crystals and fit equations of state with ASE, using an empirical (EMT) or machine-learned (MACE-MP-0) potential.

  calcs   python relax.py calcs                                           which calculators work here and what they cover
  energy  python relax.py energy structure.cif --calc emt                 single point: energy, energy/atom, max force, pressure
  relax   python relax.py relax structure.cif --calc mace-mp --out relaxed.cif [--fixed-cell] [--fmax 0.03 --steps 400]
  eos     python relax.py eos structure.cif --calc emt [--strain 0.06 --points 9]     energy-volume curve, Birch-Murnaghan fit, V0, B0 (GPa)

Needs ase. EMT covers only Al Cu Ag Au Ni Pd Pt H C N O (and Pb, Fe do not work); mace-mp needs `pip install mace-torch` and downloads the MACE-MP-0 weights once.
Every result states the calculator, because a number is only as good as the potential that produced it.
"""
import argparse, json, os, sys, warnings
warnings.filterwarnings("ignore")

EMT_ELEMENTS = {"H", "C", "N", "O", "Al", "Ni", "Cu", "Pd", "Ag", "Pt", "Au"}


def need_ase():
    try: import ase  # noqa
    except ImportError: raise ValueError("ase is required: pip install ase")


def get_calc(name, device="cpu"):
    need_ase()
    if name == "emt":
        from ase.calculators.emt import EMT
        return EMT()
    if name in ("mace-mp", "mace-mp-small", "mace-mp-medium"):
        import contextlib
        with contextlib.redirect_stdout(sys.stderr):      # MACE prints notices at import and at load; keep stdout clean for JSON
            try: from mace.calculators import mace_mp
            except ImportError: raise ValueError("mace-torch is required for mace-mp: pip install mace-torch")
            return mace_mp(model="medium" if name.endswith("medium") else "small", device=device, default_dtype="float64", dispersion=False)
    raise ValueError(f"unknown calculator '{name}' (emt, mace-mp, mace-mp-medium)")


def load(path, calc):
    need_ase()
    from ase.io import read
    atoms = read(path)
    if calc == "emt":
        bad = sorted(set(atoms.get_chemical_symbols()) - EMT_ELEMENTS)
        if bad: raise ValueError(f"EMT does not cover {bad}; it supports {sorted(EMT_ELEMENTS)}. Use --calc mace-mp")
    atoms.pbc = True
    return atoms


def describe(atoms):
    import numpy as np
    f = atoms.get_forces(); st = atoms.get_stress(voigt=False) if atoms.pbc.all() else None
    return {"n_atoms": len(atoms), "formula": atoms.get_chemical_formula(empirical=True), "energy_eV": round(float(atoms.get_potential_energy()), 6),
            "energy_per_atom_eV": round(float(atoms.get_potential_energy()) / len(atoms), 6), "max_force_eV_A": round(float(np.abs(f).max()) if len(f) else 0.0, 6),
            "volume_A3": round(float(atoms.get_volume()), 5), "volume_per_atom_A3": round(float(atoms.get_volume()) / len(atoms), 5),
            "pressure_GPa": None if st is None else round(float(-np.trace(st) / 3 / 0.006241509074), 4)}


def relax(path, calc, out=None, fixed_cell=False, fmax=0.03, steps=400, rattle=0.0, seed=0):
    from ase.optimize import BFGS, FIRE
    atoms = load(path, calc); atoms.calc = get_calc(calc)
    if rattle:
        import numpy as np
        atoms.rattle(stdev=rattle, seed=seed)
    before = describe(atoms)
    obj = atoms
    if not fixed_cell:
        try: from ase.filters import FrechetCellFilter as Filt
        except ImportError: from ase.constraints import ExpCellFilter as Filt
        obj = Filt(atoms)
    opt = FIRE(obj, logfile=None) if len(atoms) > 200 else BFGS(obj, logfile=None)
    conv = opt.run(fmax=fmax, steps=steps)
    after = describe(atoms)
    res = {"calculator": calc, "converged": bool(conv), "steps": int(opt.get_number_of_steps()), "fmax_target": fmax, "cell_relaxed": not fixed_cell,
           "before": before, "after": after, "volume_change_pct": round(100 * (after["volume_A3"] - before["volume_A3"]) / before["volume_A3"], 3),
           "energy_change_eV_per_atom": round(after["energy_per_atom_eV"] - before["energy_per_atom_eV"], 6), "lattice_A": [round(float(x), 5) for x in atoms.cell.cellpar()]}
    if not conv: res["warning"] = f"not converged to fmax={fmax} in {steps} steps; treat energies as unreliable"
    if out:
        from ase.io import write
        write(out, atoms); res["written"] = out
    return res


def birch_murnaghan(V, E0, V0, B0, B1):
    eta = (V0 / V) ** (2 / 3)
    return E0 + 9 * V0 * B0 / 16 * ((eta - 1) ** 3 * B1 + (eta - 1) ** 2 * (6 - 4 * eta))


def eos(path, calc, strain=0.06, points=9):
    import numpy as np
    if points < 5: raise ValueError("--points must be at least 5")
    atoms0 = load(path, calc); atoms0.calc = get_calc(calc); V, E = [], []
    for s in np.linspace(-strain, strain, points):
        a = atoms0.copy(); a.set_cell(atoms0.cell * (1 + s), scale_atoms=True); a.calc = get_calc(calc); V.append(a.get_volume()); E.append(a.get_potential_energy())
    V, E = np.array(V), np.array(E)
    try:
        from scipy.optimize import curve_fit
        i = int(np.argmin(E)); p0 = [E[i], V[i], 100 * 0.006241509, 4.0]
        popt, _ = curve_fit(birch_murnaghan, V, E, p0=p0, maxfev=20000)
        E0, V0, B0, B1 = popt
    except ImportError:
        c = np.polyfit(V, E, 3); r = np.roots(np.polyder(c)); r = r[(np.isreal(r)) & (r.real > V.min()) & (r.real < V.max())].real
        if not len(r): raise ValueError("no minimum inside the sampled volume range; widen --strain")
        V0 = float(r[np.argmin(np.polyval(c, r))]); E0 = float(np.polyval(c, V0)); B0 = V0 * float(np.polyval(np.polyder(c, 2), V0)); B1 = float("nan")
    inside = V.min() <= V0 <= V.max()
    res = {"calculator": calc, "formula": atoms0.get_chemical_formula(empirical=True), "n_atoms": len(atoms0), "V0_A3": round(float(V0), 4), "V0_per_atom_A3": round(float(V0) / len(atoms0), 4),
           "E0_eV": round(float(E0), 5), "B0_GPa": round(float(B0) / 0.006241509074, 2), "B0_prime": None if B1 != B1 else round(float(B1), 3),
           "lattice_scale_to_minimum": round((float(V0) / atoms0.get_volume()) ** (1 / 3), 5), "points": [{"V": round(float(v), 4), "E": round(float(e), 6)} for v, e in zip(V, E)]}
    if not inside: res["warning"] = "fitted minimum lies outside the sampled volumes; the structure is far from equilibrium, relax first or widen --strain"
    if atoms0.get_chemical_formula(empirical=True) and len(set(atoms0.get_chemical_symbols())) == 1 and False: pass
    return res


def calcs():
    out = {"emt": {"available": True, "covers": sorted(EMT_ELEMENTS), "note": "effective-medium theory; fast; qualitative for metals, not for oxides or semiconductors"}}
    try:
        import contextlib
        with contextlib.redirect_stdout(sys.stderr): import mace  # noqa
        out["mace-mp"] = {"available": True, "covers": "89 elements (Materials Project trajectories, PBE/PBE+U)", "note": "universal ML potential; softens bonds, so expect underestimated forces and stiffness; first use downloads weights"}
    except ImportError: out["mace-mp"] = {"available": False, "install": "pip install mace-torch"}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("calcs")
    for n in ("energy", "relax", "eos"):
        s = sub.add_parser(n); s.add_argument("cif"); s.add_argument("--calc", default="emt")
        if n == "relax":
            s.add_argument("--out"); s.add_argument("--fixed-cell", action="store_true"); s.add_argument("--fmax", type=float, default=0.03); s.add_argument("--steps", type=int, default=400)
            s.add_argument("--rattle", type=float, default=0.0, help="random displacement (A, stdev) applied before relaxing"); s.add_argument("--seed", type=int, default=0)
        if n == "eos": s.add_argument("--strain", type=float, default=0.06); s.add_argument("--points", type=int, default=9)
    a = ap.parse_args()
    if a.cmd == "calcs": print(json.dumps(calcs(), indent=1))
    elif a.cmd == "energy":
        atoms = load(a.cif, a.calc); atoms.calc = get_calc(a.calc); print(json.dumps({"calculator": a.calc, **describe(atoms)}, indent=1))
    elif a.cmd == "relax": print(json.dumps(relax(a.cif, a.calc, a.out, a.fixed_cell, a.fmax, a.steps, a.rattle, a.seed), indent=1))
    else: print(json.dumps(eos(a.cif, a.calc, a.strain, a.points), indent=1))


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
