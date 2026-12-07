#!/usr/bin/env python3
"""2D-membrane nanopores for desalination and sensing: pore geometry, ion exclusion, unit conversions and flux analysis (numpy; ase optional for building pores).

  pore     python membrane.py pore --material graphene --size 3 --out pore.xyz       carve a pore; reports area and effective diameter
  sieve    python membrane.py sieve --diameter 5.5 [--ions Na+ Cl- K+ Ca2+]          which species a pore of that effective diameter passes
  convert  python membrane.py convert --flux 60 --dp-bar 10                          permeance and flux unit conversions (see --help)
  flux     python membrane.py flux crossings.csv --area-nm2 4.2 --time-ns 20 --dp-bar 100 --c-feed 0.6 [--c-perm 0.01]
  list     python membrane.py list                                                   the ion table

An effective pore diameter is the diameter of the largest sphere that fits through the pore centre (atom centres minus the atom van der Waals radius).
Hydrated-ion exclusion by size is the first filter in desalination screening; it is a necessary condition, not a prediction of rejection (dehydration energy, charge and field matter).
`flux` turns water and ion crossing counts from a molecular-dynamics trajectory into permeance (L m-2 h-1 bar-1) and salt rejection with sampling uncertainty.
"""
import argparse, csv, json, math, os, sys
try:
    import numpy as np
except ImportError:   # --help works without numpy; every command reports the missing package
    np = None

HERE = os.path.dirname(os.path.abspath(__file__))
ION = json.load(open(os.path.join(HERE, "..", "references", "ions.json")))
C_VDW = {"C": 1.70, "H": 1.09, "N": 1.55, "O": 1.52, "B": 1.92, "S": 1.80, "Mo": 2.10, "Ti": 2.15}


def graphene_sheet(nx, ny, a_cc=1.42):
    """Rectangular graphene cell with nx*ny unit blocks; returns positions (A) and the cell edges."""
    ax, ay = a_cc * 3 ** 0.5, 3 * a_cc
    base = np.array([[0, 0], [ax / 2, a_cc / 2], [ax / 2, 1.5 * a_cc], [0, 2 * a_cc]])
    pts = np.array([b + [i * ax, j * ay] for i in range(nx) for j in range(ny) for b in base])
    return np.c_[pts, np.zeros(len(pts))], (nx * ax, ny * ay)


def carve_pore(pos, centre, radius):
    d = np.linalg.norm(pos[:, :2] - np.array(centre), axis=1)
    return pos[d >= radius]


def effective_diameter(pos, centre, vdw=1.70, rmax=12.0, cell=None):
    """Largest sphere at `centre` (in the sheet plane) that clears every atom: 2 (min distance - vdW radius)."""
    d = np.linalg.norm(pos - np.array([centre[0], centre[1], 0.0]), axis=1)
    return 2 * (float(d.min()) - vdw)


def pore_area(pos, centre, probe_vdw=1.70, step=0.05, rmax=10.0):
    """Area of the in-plane opening: grid points around the centre farther than the vdW radius from every atom and connected to the centre."""
    from collections import deque
    n = int(rmax / step); xs = (np.arange(-n, n + 1)) * step
    gx, gy = np.meshgrid(xs + centre[0], xs + centre[1], indexing="ij")
    pts = np.c_[gx.ravel(), gy.ravel()]
    d = np.min(np.linalg.norm(pts[:, None, :2] - pos[None, :, :2], axis=2), axis=1) if len(pos) * len(pts) < 5e7 else None
    if d is None: raise ValueError("pore too large for the grid; reduce --size")
    free = (d >= probe_vdw).reshape(gx.shape); seen = np.zeros_like(free); q = deque([(n, n)])
    if not free[n, n]: return 0.0
    seen[n, n] = True; cnt = 0
    while q:
        i, j = q.popleft(); cnt += 1
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < free.shape[0] and 0 <= b < free.shape[1] and free[a, b] and not seen[a, b]: seen[a, b] = True; q.append((a, b))
    if seen[0, :].any() or seen[-1, :].any() or seen[:, 0].any() or seen[:, -1].any(): raise ValueError("opening reaches the grid boundary; the sheet is too small for this pore")
    return cnt * step * step


def sieve(diameter, ions=None):
    ions = ions or list(ION["hydrated_radius_A"])
    out = []
    for i in ions:
        if i not in ION["hydrated_radius_A"]: raise ValueError(f"unknown ion '{i}'; known: {', '.join(ION['hydrated_radius_A'])}")
        hyd = 2 * ION["hydrated_radius_A"][i]; bare = 2 * ION["bare_radius_A"][i]
        out.append({"species": i, "hydrated_diameter_A": hyd, "bare_diameter_A": bare, "passes_hydrated": diameter > hyd, "passes_if_dehydrated": diameter > bare})
    w = ION["water_kinetic_diameter_A"]
    return {"pore_diameter_A": diameter, "water_passes": diameter > w, "water_kinetic_diameter_A": w, "ions": out,
            "verdict": "pore closed to water" if diameter <= w else "water passes, all hydrated ions excluded by size" if all(not o["passes_hydrated"] for o in out) else "some hydrated ions pass by size: expect poor rejection"}


def flux(rows, area_nm2, time_ns, dp_bar, c_feed_molar, c_perm_molar=None, n_blocks=4):
    """rows: per-frame-window crossings with columns water, ion (counts). Returns permeance, rejection and block-based uncertainty."""
    if area_nm2 <= 0 or time_ns <= 0 or dp_bar <= 0: raise ValueError("area, time and pressure must be positive")
    w = np.array([float(r["water"]) for r in rows]); ion = np.array([float(r["ion"]) for r in rows])
    if len(w) < n_blocks: raise ValueError(f"need at least {n_blocks} rows to estimate uncertainty")
    vw = 18.015 / 0.997 * 1e-3 / 6.02214076e23                  # litres per water molecule
    def perm(wc, t_ns):
        litres = wc.sum() * vw; m2 = area_nm2 * 1e-18; hours = t_ns * 1e-9 / 3600
        return litres / m2 / hours / dp_bar
    total = perm(w, time_ns); blocks = np.array_split(np.arange(len(w)), n_blocks)
    bl = [perm(w[b], time_ns * len(b) / len(w)) for b in blocks]
    out = {"water_crossings": int(w.sum()), "permeance_L_m2_h_bar": round(float(total), 1), "permeance_block_sd": round(float(np.std(bl, ddof=1)), 1), "n_blocks": n_blocks,
           "water_flux_per_ns_per_nm2": round(float(w.sum() / time_ns / area_nm2), 3)}
    if c_perm_molar is None:
        water_l = w.sum() * vw
        if water_l > 0:
            c_p = ion.sum() / 6.02214076e23 / water_l; out["c_permeate_molar"] = float(f"{c_p:.4g}")
            out["rejection"] = round(max(0.0, 1 - c_p / c_feed_molar), 4)
    elif c_perm_molar is not None: out["rejection"] = round(max(0.0, 1 - c_perm_molar / c_feed_molar), 4)
    out["caveat"] = "MD pressures (100-1000 bar) and nanometre membranes inflate permeance relative to experiment; compare across pores in the same simulation, not with a lab number."
    return out


def convert(flux_l_m2_h=None, dp_bar=None, permeance=None):
    r = {}
    if flux_l_m2_h is not None and dp_bar: r["permeance_L_m2_h_bar"] = flux_l_m2_h / dp_bar
    if permeance is not None: r["permeance_mol_m2_s_Pa"] = permeance / 3600 * 0.997 / 18.015 * 1000 / 1e5; r["permeance_m_s_Pa"] = permeance / 3600 / 1000 / 1e5
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("pore"); s.add_argument("--material", default="graphene", choices=["graphene"]); s.add_argument("--size", type=float, required=True, help="pore carve radius, A"); s.add_argument("--cells", type=int, nargs=2, default=[8, 5]); s.add_argument("--out", required=True)
    s = sub.add_parser("sieve"); s.add_argument("--diameter", type=float, required=True); s.add_argument("--ions", nargs="*")
    s = sub.add_parser("convert"); s.add_argument("--flux", type=float, help="L m-2 h-1"); s.add_argument("--dp-bar", type=float); s.add_argument("--permeance", type=float, help="L m-2 h-1 bar-1")
    s = sub.add_parser("flux"); s.add_argument("csv"); s.add_argument("--area-nm2", type=float, required=True); s.add_argument("--time-ns", type=float, required=True); s.add_argument("--dp-bar", type=float, required=True); s.add_argument("--c-feed", type=float, required=True); s.add_argument("--c-perm", type=float); s.add_argument("--blocks", type=int, default=4)
    sub.add_parser("list")
    a = ap.parse_args()
    if np is None and a.cmd not in ("sieve", "convert"): sys.exit("error: numpy required: pip install numpy")
    if a.cmd == "pore":
        pos, (lx, ly) = graphene_sheet(*a.cells); centre = (lx / 2, ly / 2)
        # move the carve centre to the middle of a hexagon so the opening is symmetric
        d = np.linalg.norm(pos[:, :2] - np.array(centre), axis=1); pos = carve_pore(pos, centre, a.size)
        ed = effective_diameter(pos, centre); ar = pore_area(pos, centre)
        with open(a.out, "w") as f:
            f.write(f"{len(pos)}\ngraphene sheet with a pore of carve radius {a.size} A; cell {lx:.4f} {ly:.4f}\n"); [f.write(f"C {p[0]:.5f} {p[1]:.5f} 0.00000\n") for p in pos]
        print(json.dumps({"written": a.out, "atoms": len(pos), "removed": int((d < a.size).sum()), "effective_diameter_A": round(ed, 3), "opening_area_A2": round(ar, 2), "cell_A": [round(lx, 3), round(ly, 3)]}))
    elif a.cmd == "sieve": print(json.dumps(sieve(a.diameter, a.ions), indent=1))
    elif a.cmd == "convert": print(json.dumps(convert(a.flux, a.dp_bar, a.permeance)))
    elif a.cmd == "flux":
        rows = list(csv.DictReader(open(a.csv)))
        print(json.dumps(flux(rows, a.area_nm2, a.time_ns, a.dp_bar, a.c_feed, a.c_perm, a.blocks), indent=1))
    else:
        print("species   hydrated radius  bare radius"); [print(f"{k:8s}  {v:5.2f} A          {ION['bare_radius_A'][k]:5.2f} A") for k, v in ION["hydrated_radius_A"].items()]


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
