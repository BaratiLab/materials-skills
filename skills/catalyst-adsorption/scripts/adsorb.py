#!/usr/bin/env python3
"""Adsorption on metal surfaces: build a slab, enumerate sites, relax the adsorbate at every site, rank by adsorption energy (ase, numpy).

  slab     python adsorb.py slab Pt --facet fcc111 --size 3 3 4 --vacuum 10 --out pt111.cif
  sites    python adsorb.py sites pt111.cif                                   top / bridge / hollow sites with xy and the layer below each hollow
  energy   python adsorb.py energy pt111.cif CO --calc emt --out runs/ [--sites top,fcc,hcp,bridge] [--fmax 0.05]
  describe python adsorb.py describe runs/CO_fcc.cif --adsorbate-atoms 2      text description of the bonding environment (for language models)
  list     python adsorb.py list                                              supported adsorbates, facets and gas-phase references

Adsorption energy E_ads = E(slab+adsorbate) - E(slab) - E(gas reference), negative = binds. References: CO -> CO(g), H -> 1/2 H2, O -> 1/2 O2, N -> 1/2 N2,
OH -> H2O - 1/2 H2 (needs an H2O-capable calculator; not EMT). The bottom layers are fixed, the rest relaxes. The same potential computes every term.
"""
import argparse, json, os, sys, warnings
try:
    import numpy as np
except ImportError:   # --help works without numpy; every command reports the missing package
    np = None
warnings.filterwarnings("ignore")

FACETS = {"fcc111": "fcc111", "fcc100": "fcc100", "fcc110": "fcc110", "bcc110": "bcc110", "hcp0001": "hcp0001"}
ADSORBATES = {  # name: (atoms, positions relative to the binding atom, binding atom index, gas reference formula, reference scale)
    "CO": (["C", "O"], [[0, 0, 0], [0, 0, 1.15]], 0, "CO", 1.0),
    "H": (["H"], [[0, 0, 0]], 0, "H2", 0.5),
    "O": (["O"], [[0, 0, 0]], 0, "O2", 0.5),
    "N": (["N"], [[0, 0, 0]], 0, "N2", 0.5),
    "C": (["C"], [[0, 0, 0]], 0, "C", 1.0),
}
HEIGHT = {"CO": 1.8, "H": 1.0, "O": 1.3, "N": 1.3, "C": 1.3}


def need_ase():
    try: import ase  # noqa
    except ImportError: raise ValueError("ase is required: pip install ase")


def build_slab(metal, facet, size, vacuum, a=None):
    need_ase()
    from ase import build
    if facet not in FACETS: raise ValueError(f"facet must be one of {sorted(FACETS)}")
    fn = getattr(build, facet)
    kw = {"a": a} if a else {}
    atoms = fn(metal, size=tuple(size), vacuum=vacuum, orthogonal=False, **kw) if facet in ("fcc111", "hcp0001", "bcc110") else fn(metal, size=tuple(size), vacuum=vacuum, **kw)
    return atoms


def layers(atoms, tol=0.5):
    z = atoms.positions[:, 2]; order = np.argsort(z); groups = []
    for i in order:
        if groups and abs(z[i] - z[groups[-1][-1]]) < tol: groups[-1].append(int(i))
        else: groups.append([int(i)])
    return groups  # bottom -> top


def find_sites(atoms):
    """Top, bridge and hollow sites over the top layer. Hollow sites are labelled hcp (atom in the second layer below) or fcc (none) for close-packed faces."""
    from itertools import combinations
    L = layers(atoms); top = L[-1]; second = L[-2] if len(L) > 1 else []
    P = atoms.positions; cell = atoms.cell.array; ztop = P[top, 2].mean()
    ext = []                                    # top atoms with periodic images in the plane
    for i in top:
        for sx in (-1, 0, 1):
            for sy in (-1, 0, 1): ext.append((i, P[i, :2] + sx * cell[0, :2] + sy * cell[1, :2]))
    xy = np.array([e[1] for e in ext]); idx = [e[0] for e in ext]
    D = np.linalg.norm(xy[:, None] - xy[None], axis=2); nn = D[D > 0.1].min()
    inv = np.linalg.inv(cell[:2, :2])
    def inside(p):
        f = p @ inv; return -1e-6 <= f[0] < 1 - 1e-6 and -1e-6 <= f[1] < 1 - 1e-6
    sites, seen = [], []
    prim = primitive_vectors(P[top, :2], cell[:2, :2], nn)
    pinv = np.linalg.inv(prim)
    def add(kind, p, below=None):
        f = (p @ pinv) % 1.0
        f[np.abs(f - 1.0) < 1e-3] = 0.0
        if any(np.linalg.norm(((f - s) + 0.5) % 1.0 - 0.5) < 1e-3 and k == kind for s, k in seen): return
        seen.append((f, kind)); q = p; sites.append({"kind": kind, "xy": [round(float(q[0]), 4), round(float(q[1]), 4)], "z_surface": round(float(ztop), 4), **({"below": below} if below else {})})
    for i in top:
        add("top", P[i, :2])
    n = len(xy)
    for a, b in combinations(range(n), 2):
        if D[a, b] < 1.15 * nn:
            mid = (xy[a] + xy[b]) / 2
            if inside(mid) or inside(mid + cell[0, :2]) or inside(mid - cell[0, :2]) or inside(mid + cell[1, :2]) or inside(mid - cell[1, :2]): add("bridge", mid)
    for a, b, c in combinations(range(n), 3):
        if D[a, b] < 1.15 * nn and D[b, c] < 1.15 * nn and D[a, c] < 1.15 * nn:
            cen = (xy[a] + xy[b] + xy[c]) / 3
            below = None
            if second:
                dmin = min(np.linalg.norm((((P[j, :2] - cen) @ pinv + 0.5) % 1.0 - 0.5) @ prim) for j in second)
                below = "atom" if dmin < 0.3 * nn else "none"
            kind = ("hcp" if below == "atom" else "fcc") if len(second) else "hollow"
            add(kind, cen, below)
    for q in combinations(range(n), 4):          # four-fold hollows on square lattices such as fcc(100)
        dd = sorted(D[a, b] for a, b in combinations(q, 2))
        if dd[0] > 0.1 and dd[3] < 1.15 * nn and 1.3 * nn < dd[4] < 1.55 * nn and dd[5] < 1.55 * nn:
            cen = xy[list(q)].mean(axis=0)
            below = None
            if second:
                dmin = min(np.linalg.norm((((P[j, :2] - cen) @ pinv + 0.5) % 1.0 - 0.5) @ prim) for j in second); below = "atom" if dmin < 0.3 * nn else "none"
            add("hollow", cen, below)
    return sites, float(nn)


def primitive_vectors(xy_top, cell2, nn):
    """Two shortest non-parallel in-plane translations that map the top layer onto itself (the surface primitive cell)."""
    cands = []
    for i in range(len(xy_top)):
        for sx in range(-2, 3):
            for sy in range(-2, 3):
                v = xy_top[0] - xy_top[i] + sx * cell2[0] + sy * cell2[1]
                if np.linalg.norm(v) > 1e-6: cands.append(v)
    cands.sort(key=lambda v: np.linalg.norm(v)); t1 = cands[0]
    t2 = next(v for v in cands if abs(t1[0] * v[1] - t1[1] * v[0]) > 1e-3 * np.linalg.norm(t1) * np.linalg.norm(v))
    return np.array([t1, t2])


def gas_energy(formula, calc):
    from ase.build import molecule
    from ase import Atoms
    from ase.optimize import BFGS
    at = Atoms("C") if formula == "C" else molecule(formula)
    at.cell = [12, 12, 12]; at.center(); at.pbc = False; at.calc = calc
    if len(at) > 1: BFGS(at, logfile=None).run(fmax=0.02, steps=200)
    return float(at.get_potential_energy())


def energies(slab_path, adsorbate, calc_name, out_dir, which=None, fmax=0.05, steps=200, fix_layers=2):
    need_ase()
    from ase.io import read, write
    from ase.constraints import FixAtoms
    from ase.optimize import BFGS
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mlip-relaxation", "scripts"))
    if adsorbate not in ADSORBATES: raise ValueError(f"adsorbate must be one of {sorted(ADSORBATES)}")
    names, rel, bind, gas, scale = ADSORBATES[adsorbate]
    slab = read(slab_path); slab.pbc = [True, True, False] if False else True
    calc = _calc(calc_name)
    if calc_name == "emt":
        bad = sorted(set(slab.get_chemical_symbols()) - {"Al", "Cu", "Ag", "Au", "Ni", "Pd", "Pt"})
        if bad: raise ValueError(f"EMT slab metals: Al Cu Ag Au Ni Pd Pt (got {bad}); use --calc mace-mp")
    Ls = layers(slab); fixed = [i for l in Ls[:fix_layers] for i in l] if len(Ls) > fix_layers else []
    slab.set_constraint(FixAtoms(fixed)); slab.calc = calc
    BFGS(slab, logfile=None).run(fmax=fmax, steps=steps); e_slab = float(slab.get_potential_energy())
    e_gas = gas_energy(gas, _calc(calc_name)) * scale
    sites, nn = find_sites(slab)
    if which: sites = [s for s in sites if s["kind"] in which]
    if not sites: raise ValueError("no sites matched")
    os.makedirs(out_dir, exist_ok=True); rows = []
    from ase import Atoms
    for k, s in enumerate(sites):
        at = slab.copy(); at.set_constraint(FixAtoms(fixed)); pos = np.array(rel, float) + [s["xy"][0], s["xy"][1], s["z_surface"] + HEIGHT[adsorbate]]
        ads = Atoms(names, positions=pos); n0 = len(at); at += ads; at.set_constraint(FixAtoms(fixed)); at.calc = _calc(calc_name)
        opt = BFGS(at, logfile=None); conv = opt.run(fmax=fmax, steps=steps); e = float(at.get_potential_energy())
        ba = n0 + bind; z_rise = float(at.positions[ba, 2] - at.positions[[i for l in layers(slab)[-1:] for i in l], 2].mean())
        dist = at.get_distances(ba, list(range(n0)), mic=True); neighbours = [(at[i].symbol, round(float(dist[i]), 3)) for i in np.argsort(dist)[:4] if dist[i] < 3.2]
        final_kind = classify_final(at, n0, ba, nn)
        fn = os.path.join(out_dir, f"{adsorbate}_{s['kind']}{k}.cif"); write(fn, at)
        rows.append({"start_site": s["kind"], "final_site": final_kind, "E_ads_eV": round(e - e_slab - e_gas, 4), "height_A": round(z_rise, 3), "converged": bool(conv), "neighbours": neighbours, "file": fn})
    rows.sort(key=lambda r: r["E_ads_eV"])
    uniq = []
    for r in rows:
        if not any(abs(r["E_ads_eV"] - u["E_ads_eV"]) < 0.02 and r["final_site"] == u["final_site"] for u in uniq): uniq.append(r)
    best = uniq[0]
    return {"calculator": calc_name, "adsorbate": adsorbate, "slab": os.path.basename(slab_path), "reference": f"{scale:g} x {gas}(g)", "E_slab_eV": round(e_slab, 5), "E_gas_ref_eV": round(e_gas, 5),
            "n_sites_tried": len(rows), "unique_minima": uniq, "best": {"final_site": best["final_site"], "E_ads_eV": best["E_ads_eV"], "file": best["file"]},
            **({"warning": f"{sum(not r['converged'] for r in rows)} relaxation(s) did not converge"} if any(not r["converged"] for r in rows) else {})}


def _calc(name):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mlip-relaxation", "scripts"))
    if name == "emt":
        from ase.calculators.emt import EMT
        return EMT()
    try:
        import relax
        return relax.get_calc(name)
    except ImportError: raise ValueError("calculators other than emt come from the mlip-relaxation skill (keep both skills installed)")


def classify_final(at, n0, ba, nn):
    d = at.get_distances(ba, list(range(n0)), mic=True)
    # only count surface-layer atoms within 1.35 x the bond length of the closest one
    z = at.positions[:n0, 2]; top = z > z.max() - 0.6
    dt = np.where(top, d, np.inf); dmin = dt.min(); k = int((dt < dmin * 1.15 + 0.15).sum())
    return {1: "top", 2: "bridge", 3: "hollow", 4: "4-fold hollow"}.get(k, f"{k}-fold")


def describe(path, n_ads):
    need_ase()
    from ase.io import read
    at = read(path); n = len(at); ads = list(range(n - n_ads, n)); surf = list(range(0, n - n_ads))
    out = []
    for i in ads:
        d = at.get_distances(i, surf, mic=True); order = np.argsort(d)
        near = [(at[surf[j]].symbol, float(d[j])) for j in order[:6] if d[j] < 3.0]
        out.append(f"{at[i].symbol} adsorbate atom {i - n + n_ads + 1} has {len([x for x in near if x[1] < 2.7])} surface neighbours within 2.7 A: " + (", ".join(f"{s} at {r:.2f} A" for s, r in near) or "none within 3.0 A"))
    top = layers(at)[-1] if n_ads == 0 else layers(at[:n - n_ads])[-1]
    comp = {}
    for s in at[:n - n_ads].get_chemical_symbols(): comp[s] = comp.get(s, 0) + 1
    ads_f = "".join(a.symbol for a in at[n - n_ads:])
    return f"{ads_f} on a slab of {', '.join(f'{k}{v}' for k, v in sorted(comp.items()))} with {len(layers(at[:n - n_ads]))} layers. " + " ".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("slab"); s.add_argument("metal"); s.add_argument("--facet", default="fcc111"); s.add_argument("--size", nargs=3, type=int, default=[3, 3, 4]); s.add_argument("--vacuum", type=float, default=10.0); s.add_argument("--a", type=float); s.add_argument("--out", required=True)
    s = sub.add_parser("sites"); s.add_argument("slab")
    s = sub.add_parser("energy"); s.add_argument("slab"); s.add_argument("adsorbate"); s.add_argument("--calc", default="emt"); s.add_argument("--out", required=True); s.add_argument("--sites"); s.add_argument("--fmax", type=float, default=0.05); s.add_argument("--steps", type=int, default=200); s.add_argument("--fix-layers", type=int, default=2)
    s = sub.add_parser("describe"); s.add_argument("cif"); s.add_argument("--adsorbate-atoms", type=int, required=True)
    sub.add_parser("list")
    a = ap.parse_args()
    if np is None and a.cmd not in ("list",): sys.exit("error: numpy and ase are required: pip install numpy ase")
    if a.cmd == "slab":
        from ase.io import write
        at = build_slab(a.metal, a.facet, a.size, a.vacuum, a.a); write(a.out, at); print(json.dumps({"written": a.out, "atoms": len(at), "layers": len(layers(at)), "cell": [round(float(x), 4) for x in at.cell.cellpar()]}))
    elif a.cmd == "sites":
        from ase.io import read
        sites, nn = find_sites(read(a.slab)); print(json.dumps({"nearest_neighbour_A": round(nn, 3), "n_sites": len(sites), "by_kind": {k: sum(s["kind"] == k for s in sites) for k in sorted({s["kind"] for s in sites})}, "sites": sites}, indent=1))
    elif a.cmd == "energy": print(json.dumps(energies(a.slab, a.adsorbate, a.calc, a.out, a.sites.split(",") if a.sites else None, a.fmax, a.steps, a.fix_layers), indent=1))
    elif a.cmd == "describe": print(describe(a.cif, a.adsorbate_atoms))
    else:
        print("adsorbates:", ", ".join(f"{k} (ref {v[4]:g} x {v[3]})" for k, v in ADSORBATES.items())); print("facets:", ", ".join(FACETS))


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
