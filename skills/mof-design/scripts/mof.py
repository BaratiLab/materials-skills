#!/usr/bin/env python3
"""Metal-organic framework geometry: building blocks, density and pore metrics from a CIF (numpy and scipy; crystal-structure-tools supplies the CIF reader).

  analyze  python mof.py analyze framework.cif [--spacing 0.4] [--probe 1.3]
  pores    python mof.py pores framework.cif [--spacing 0.4]                 largest cavity and pore-limiting diameters only

Reports: formula, metal nodes, density, geometric void fraction, probe-accessible void fraction, largest included sphere (LCD) and the pore-limiting diameter (PLD,
the largest sphere that can percolate through the framework). Distances use van der Waals radii (Bondi/CCDC); the grid error is about one spacing, which is
stated in the output. These are the descriptors that MOFormer-style predictors and MOF generators are judged on (porosity, density); the numbers are geometric, not adsorption data.
"""
import argparse, json, os, sys
try:
    import numpy as np
except ImportError:   # --help works without numpy; every command reports the missing package
    np = None

HERE = os.path.dirname(os.path.abspath(__file__))
for cand in (os.path.join(HERE, "..", "..", "crystal-structure-tools", "scripts"), HERE):
    if os.path.exists(os.path.join(cand, "crystal.py")): sys.path.insert(0, cand); break
VDW = {"H": 1.09, "He": 1.40, "Li": 1.82, "B": 1.92, "C": 1.70, "N": 1.55, "O": 1.52, "F": 1.47, "Na": 2.27, "Mg": 1.73, "Al": 1.84, "Si": 2.10, "P": 1.80, "S": 1.80, "Cl": 1.75,
       "K": 2.75, "Ca": 2.31, "Ti": 2.15, "V": 2.05, "Cr": 2.05, "Mn": 2.05, "Fe": 2.05, "Co": 2.00, "Ni": 1.63, "Cu": 1.40, "Zn": 1.39, "Ga": 1.87, "Br": 1.85, "Zr": 2.23, "Mo": 2.10,
       "Ru": 2.05, "Pd": 1.63, "Ag": 1.72, "Cd": 1.58, "In": 1.93, "Sn": 2.17, "I": 1.98, "Hf": 2.23, "Pt": 1.75, "Au": 1.66, "Mg ": 1.73, "Y": 2.19, "La": 2.43, "Ce": 2.42}
METALS = {"Li", "Na", "K", "Mg", "Ca", "Al", "Ga", "In", "Sn", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn", "Zr", "Mo", "Ru", "Pd", "Ag", "Cd", "Hf", "Pt", "Au", "Y", "La", "Ce", "Sc", "Nb", "Ta", "W", "Re", "Os", "Ir", "Rh", "Tb", "Eu", "Gd", "Nd", "Sm", "Er", "Yb", "Dy", "Ho", "Lu", "Pr", "Tm", "Pb", "Bi", "Be"}


def need():
    try: import scipy  # noqa
    except ImportError: raise ValueError("scipy is required: pip install scipy")
    import crystal  # noqa


def free_radius_grid(L, sites, spacing):
    from scipy.spatial import cKDTree
    A = np.array(L); n = [max(8, int(round(np.linalg.norm(A[i]) / spacing))) for i in range(3)]
    F = np.array([s[1] for s in sites]); el = [s[0] for s in sites]; r = np.array([VDW.get(e, 2.0) for e in el])
    unknown = sorted({e for e in el if e not in VDW})
    shifts = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)])
    img = (F[None] + shifts[:, None]).reshape(-1, 3) @ A; rr = np.tile(r, len(shifts))
    tree = cKDTree(img)
    g = np.stack(np.meshgrid(*[np.arange(m) / m for m in n], indexing="ij"), -1).reshape(-1, 3) @ A
    kk = min(10, len(img)); d, idx = tree.query(g, k=kk)
    free = (d - rr[idx]).min(axis=1)
    return free.reshape(n), n, unknown


def percolates(mask):
    """True if the True-region of a periodic 3D boolean grid connects to its own periodic image along any axis."""
    from scipy.ndimage import label
    for ax in range(3):
        big = np.concatenate([mask, mask], axis=ax)
        lab, _ = label(big)
        n = mask.shape[ax]
        a = np.take(lab, range(0, n), axis=ax); b = np.take(lab, range(n, 2 * n), axis=ax)
        both = (a > 0) & (a == b)
        if both.any(): return True
    return False


def analyze(path, spacing=0.4, probe=1.3):
    need()
    import crystal as C
    st = C.structure(path); L = st["lattice"]; sites = st["sites"]
    if any(s[2] < 0.999 for s in sites): raise ValueError("partial occupancies: resolve the disorder before computing pore metrics")
    free, n, unknown = free_radius_grid(L, sites, spacing)
    comp = {}
    for e, _, _ in sites: comp[e] = comp.get(e, 0) + 1
    metals = sorted(e for e in comp if e in METALS); a = C.analyse(path)
    lcd = 2 * float(free.max())
    lo, hi = 0.0, float(free.max())
    for _ in range(18):
        mid = (lo + hi) / 2
        if percolates(free >= mid): lo = mid
        else: hi = mid
    pld = 2 * lo
    out = {"formula": a["formula"], "n_atoms": len(sites), "metals": metals, "metal_atoms_per_cell": {m: comp[m] for m in metals},
           "organic_atoms_per_cell": {e: c for e, c in comp.items() if e not in METALS}, "density_g_cm3": a["density_g_cm3"], "volume_A3": a["volume_A3"],
           "void_fraction_geometric": round(float((free > 0).mean()), 4), f"accessible_fraction_probe_{probe:g}A": round(float((free >= probe).mean()), 4),
           "lcd_A": round(lcd, 2), "pld_A": round(pld, 2), "grid": n, "grid_error_A": round(spacing, 2),
           "pore_class": "microporous (<20 A)" if lcd < 20 else "mesoporous (20-500 A)", "valid_structure": a["valid"], "problems": a["problems"]}
    if unknown: out["warning"] = f"van der Waals radius assumed 2.0 A for {unknown}"
    if pld > lcd + 1e-6: out["warning"] = "PLD above LCD: grid too coarse, reduce --spacing"
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n in ("analyze", "pores"):
        s = sub.add_parser(n); s.add_argument("cif"); s.add_argument("--spacing", type=float, default=0.4); s.add_argument("--probe", type=float, default=1.3)
    a = ap.parse_args()
    if np is None: sys.exit("error: numpy and scipy required: pip install numpy scipy")
    r = analyze(a.cif, a.spacing, a.probe)
    if a.cmd == "pores": r = {k: r[k] for k in ("formula", "lcd_A", "pld_A", "grid_error_A")}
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
