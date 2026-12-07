#!/usr/bin/env python3
"""Crystal structure tools: formulas, CIF parsing, validity checks, prototypes (numpy for geometry; spglib optional for symmetry).

  formula   python crystal.py formula "Ca(OH)2" [--charge]            composition, masses, fractions, oxidation-state balance
  parse     python crystal.py parse structure.cif                      formula, cell, volume, density, sites (symmetry expanded)
  validate  python crystal.py validate structure.cif [--min-ratio 0.6] sanity checks: distances, charge, occupancy, density, cell
  proto     python crystal.py proto rocksalt Na Cl --a 5.64 --out nacl.cif       build a prototype structure and write a CIF
  compare   python crystal.py compare a.cif b.cif                      formula, volume per atom and lattice differences
  symmetry  python crystal.py symmetry structure.cif [--symprec 0.01]  space group (needs spglib)
  list      python crystal.py list                                     the prototype table

Every command prints JSON (parse, validate, compare, symmetry) so the next skill can read it. Lengths are in angstrom, density in g/cm3.
"""
import argparse, itertools, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ELEMENTS = json.load(open(os.path.join(HERE, "..", "references", "elements.json")))
AVOGADRO = 6.02214076e23


# ---------------------------------------------------------------- formulas
def parse_formula(text):
    """'Ca(OH)2' -> {'Ca': 1, 'O': 2, 'H': 2}; accepts decimals and nested groups."""
    s = text.strip().replace(" ", "")
    if not s: raise ValueError("empty formula")
    pos = 0

    def group():
        nonlocal pos
        out = {}
        while pos < len(s):
            c = s[pos]
            if c == "(" or c == "[":
                pos += 1; inner = group()
                if pos >= len(s) or s[pos] not in ")]": raise ValueError(f"unbalanced bracket in '{text}'")
                pos += 1; n = number(); [out.__setitem__(k, out.get(k, 0) + v * n) for k, v in inner.items()]
            elif c in ")]":
                return out
            else:
                m = re.match(r"[A-Z][a-z]?", s[pos:])
                if not m: raise ValueError(f"cannot read '{s[pos:]}' in formula '{text}'")
                el = m.group(0)
                if el not in ELEMENTS: raise ValueError(f"unknown element '{el}' in '{text}'")
                pos += len(el); out[el] = out.get(el, 0) + number()
        return out

    def number():
        nonlocal pos
        m = re.match(r"\d*\.?\d+(?:[eE][-+]?\d+)?|\d+", s[pos:])
        if not m: return 1.0
        pos += len(m.group(0)); return float(m.group(0))

    comp = group()
    if pos != len(s): raise ValueError(f"unbalanced bracket in '{text}'")
    return comp


def reduced(comp):
    vals = [v for v in comp.values()]
    if all(abs(v - round(v)) < 1e-8 for v in vals):
        g = math.gcd(*[int(round(v)) for v in vals]) if len(vals) > 1 else int(round(vals[0]))
        return {k: v / g for k, v in comp.items()}
    return dict(comp)


def fmt_formula(comp):
    def n(v): return "" if abs(v - 1) < 1e-8 else (str(int(round(v))) if abs(v - round(v)) < 1e-8 else f"{v:.4g}")
    def key(e): return (ELEMENTS[e]["X"] if ELEMENTS[e]["X"] is not None else 9, e)
    return "".join(f"{e}{n(comp[e])}" for e in sorted(comp, key=key))


def molar_mass(comp): return sum(ELEMENTS[e]["mass"] * v for e, v in comp.items())


def charge_balance(comp, limit=40):
    """Oxidation-state assignments that sum to zero. Returns (assignments, used_uncommon)."""
    els = sorted(comp)
    if len(els) == 1: return [], "elemental"
    if "C" in els and "H" in els: return [], "organic"          # carbon takes a different oxidation state in every environment; one state per element cannot balance it
    if all(ELEMENTS[e]["block"] in ("d", "f") or ELEMENTS[e]["X"] is not None and ELEMENTS[e]["X"] < 2.0 and ELEMENTS[e]["group"] in (1, 2, 11, 12, 13) for e in els) and len(els) > 1 and not any(e in ("O", "F", "Cl", "Br", "I", "S", "N", "Se", "Te", "P", "H", "C", "B", "As") for e in els):
        return [], "intermetallic"
    for pool in ("common_oxidation_states", "oxidation_states"):
        opts = [ELEMENTS[e][pool] or ELEMENTS[e]["oxidation_states"] or [0] for e in els]
        sols = []
        space = 1
        for o in opts: space *= len(o)
        if space > 200000: return [], "too many combinations"
        for combo in itertools.product(*opts):
            if abs(sum(c * comp[e] for c, e in zip(combo, els))) < 1e-6: sols.append(dict(zip(els, combo)))
            if len(sols) >= limit: break
        if sols: return sols, "common" if pool == "common_oxidation_states" else "uncommon"
    return [], "none"


# ---------------------------------------------------------------- CIF
def _tokens(line):
    return [m.group(1) or m.group(2) or m.group(3) for m in re.finditer(r"'([^']*)'(?=\s|$)|\"([^\"]*)\"(?=\s|$)|(\S+)", line)]


def read_cif(path, block=0):
    lines = [l.rstrip("\n") for l in open(path)]
    blocks, cur = [], None
    i = 0
    while i < len(lines):
        raw = lines[i]; l = raw.strip()
        if l.startswith("data_"): cur = {"name": l[5:], "items": {}, "loops": []}; blocks.append(cur); i += 1; continue
        if cur is None or not l or l.startswith("#"): i += 1; continue
        if l.startswith(";"):
            i += 1; txt = []
            while i < len(lines) and not lines[i].startswith(";"): txt.append(lines[i]); i += 1
            i += 1; cur["items"].setdefault("_text", " ".join(txt)); continue
        if l == "loop_":
            i += 1; hdr = []
            while i < len(lines) and lines[i].strip().startswith("_"): hdr.append(lines[i].strip().split()[0]); i += 1
            vals = []
            while i < len(lines):
                t = lines[i].strip()
                if t.startswith("_") or t == "loop_" or t.startswith("data_"): break
                if t.startswith(";"):
                    i += 1; buf = []
                    while i < len(lines) and not lines[i].startswith(";"): buf.append(lines[i]); i += 1
                    vals.append(" ".join(buf).strip()); i += 1; continue
                if t and not t.startswith("#"): vals.extend(_tokens(re.sub(r"\s#.*$", "", t)))
                i += 1
            if hdr and len(vals) % len(hdr): raise ValueError(f"loop with {len(hdr)} columns has {len(vals)} values; the CIF is malformed")
            cur["loops"].append({h: vals[k::len(hdr)] for k, h in enumerate(hdr)} if hdr else {})
            continue
        if l.startswith("_"):
            t = _tokens(l)
            if len(t) >= 2: cur["items"][t[0]] = " ".join(t[1:]) if len(t) > 2 and not (t[1].startswith("'")) else t[1]
            elif len(t) == 1 and i + 1 < len(lines):
                nxt = lines[i + 1].strip()
                if nxt.startswith(";"):
                    i += 2; buf = []
                    while i < len(lines) and not lines[i].startswith(";"): buf.append(lines[i]); i += 1
                    cur["items"][t[0]] = " ".join(buf).strip()
                else: cur["items"][t[0]] = _tokens(nxt)[0]; i += 1
            i += 1; continue
        i += 1
    if not blocks: raise ValueError(f"{path}: no data_ block, not a CIF")
    return blocks[block]


def _num(x):
    if x in (None, "?", "."): raise ValueError("missing numeric value")
    return float(re.sub(r"\(\d+\)$", "", x))


def _symop(expr):
    """'x,-y+1/2,z' -> function on fractional coordinates."""
    parts = [p.strip().lower().replace(" ", "") for p in expr.strip("'\"").split(",")]
    if len(parts) != 3: raise ValueError(f"bad symmetry operation '{expr}'")
    rows = []
    for p in parts:
        coef = [0.0, 0.0, 0.0]; const = 0.0
        for sign, term in re.findall(r"([+-]?)([^+-]+)", p):
            sg = -1.0 if sign == "-" else 1.0
            m = re.fullmatch(r"(\d*\.?\d*)\*?([xyz])", term)
            if m: coef["xyz".index(m.group(2))] += sg * (float(m.group(1)) if m.group(1) else 1.0)
            elif "/" in term: a, b = term.split("/"); const += sg * float(a) / float(b)
            else: const += sg * float(term)
        rows.append((coef, const))
    return lambda f: [sum(c * v for c, v in zip(r[0], f)) + r[1] for r in rows]


def lattice(a, b, c, al, be, ga):
    al, be, ga = (math.radians(x) for x in (al, be, ga))
    cx = c * math.cos(be); cy = c * (math.cos(al) - math.cos(be) * math.cos(ga)) / math.sin(ga)
    cz2 = c * c - cx * cx - cy * cy
    if cz2 <= 0: raise ValueError("cell angles are not geometrically possible")
    return [[a, 0.0, 0.0], [b * math.cos(ga), b * math.sin(ga), 0.0], [cx, cy, math.sqrt(cz2)]]


def volume(L):
    (a, b, c) = L
    return abs(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]))


def cell_params(L):
    import numpy as np
    A = np.array(L); n = np.linalg.norm(A, axis=1)
    ang = lambda i, j: math.degrees(math.acos(float(np.dot(A[i], A[j]) / (n[i] * n[j]))))
    return {"a": float(n[0]), "b": float(n[1]), "c": float(n[2]), "alpha": ang(1, 2), "beta": ang(0, 2), "gamma": ang(0, 1)}


def structure(path, block=0, tol=1e-3):
    """Read a CIF into {'lattice', 'sites': [(element, [fx,fy,fz], occupancy)], 'name'} with symmetry expanded and duplicates merged."""
    b = read_cif(path, block); it = b["items"]
    try: a, bb, c, al, be, ga = (_num(it[k]) for k in ("_cell_length_a", "_cell_length_b", "_cell_length_c", "_cell_angle_alpha", "_cell_angle_beta", "_cell_angle_gamma"))
    except KeyError as e: raise ValueError(f"{path}: missing cell item {e}")
    L = lattice(a, bb, c, al, be, ga)
    atoms = next((lp for lp in b["loops"] if "_atom_site_fract_x" in lp), None)
    if atoms is None: raise ValueError(f"{path}: no _atom_site_fract_x loop (Cartesian-only CIFs are not supported)")
    n = len(atoms["_atom_site_fract_x"])
    ops = next((lp.get("_symmetry_equiv_pos_as_xyz") or lp.get("_space_group_symop_operation_xyz") for lp in b["loops"] if "_symmetry_equiv_pos_as_xyz" in lp or "_space_group_symop_operation_xyz" in lp), None)
    ops = [_symop(o) for o in ops] if ops else [_symop("x,y,z")]
    sites = []
    for k in range(n):
        lab = atoms.get("_atom_site_type_symbol", atoms.get("_atom_site_label"))[k]
        el = re.match(r"[A-Z][a-z]?", lab.strip())
        if not el or el.group(0) not in ELEMENTS: raise ValueError(f"{path}: cannot read an element from '{lab}'")
        occ = _num(atoms["_atom_site_occupancy"][k]) if "_atom_site_occupancy" in atoms else 1.0
        f = [_num(atoms[f"_atom_site_fract_{x}"][k]) for x in "xyz"]
        placed = []
        for op in ops:
            g = [v % 1.0 for v in op(f)]
            g = [0.0 if (abs(v - 1.0) < tol or abs(v) < tol) else v for v in g]
            if not any(all(min(abs(g[i] - p[i]), 1 - abs(g[i] - p[i])) < tol for i in range(3)) for p in placed): placed.append(g)
        sites += [(el.group(0), p, occ) for p in placed]
    return {"name": b["name"], "lattice": L, "sites": sites, "items": it}


def write_cif(path, name, L, sites):
    p = cell_params(L)
    out = [f"data_{name}", "_symmetry_space_group_name_H-M 'P 1'", "_symmetry_Int_Tables_number 1",
           f"_cell_length_a {p['a']:.6f}", f"_cell_length_b {p['b']:.6f}", f"_cell_length_c {p['c']:.6f}",
           f"_cell_angle_alpha {p['alpha']:.6f}", f"_cell_angle_beta {p['beta']:.6f}", f"_cell_angle_gamma {p['gamma']:.6f}",
           "loop_", "_symmetry_equiv_pos_as_xyz", "'x, y, z'", "loop_", "_atom_site_label", "_atom_site_type_symbol",
           "_atom_site_fract_x", "_atom_site_fract_y", "_atom_site_fract_z", "_atom_site_occupancy"]
    cnt = {}
    for el, f, occ in sites:
        cnt[el] = cnt.get(el, 0) + 1
        out.append(f"{el}{cnt[el]} {el} {f[0]:.6f} {f[1]:.6f} {f[2]:.6f} {occ:.4f}")
    open(path, "w").write("\n".join(out) + "\n")


# ---------------------------------------------------------------- geometry
def min_distances(L, sites):
    """For each site, distance to its nearest neighbour over periodic images. Returns (array, pairs)."""
    import numpy as np
    A = np.array(L); F = np.array([s[1] for s in sites]); n = len(F)
    shifts = np.array(list(itertools.product((-1, 0, 1), repeat=3)))
    best = np.full(n, np.inf); who = [None] * n
    for i in range(n):
        d = F[None, :, :] + shifts[:, None, :] - F[i]            # (27, n, 3)
        cart = d @ A
        r = np.linalg.norm(cart, axis=2)
        r[(shifts == 0).all(axis=1)[:, None] & (np.arange(n)[None, :] == i)] = np.inf
        k = np.unravel_index(np.argmin(r), r.shape)
        best[i] = r[k]; who[i] = int(k[1])
    return best, who


def analyse(path, min_ratio=0.6):
    st = structure(path); L = st["lattice"]; sites = st["sites"]
    comp = {}
    for el, _, occ in sites: comp[el] = comp.get(el, 0.0) + occ
    vol = volume(L); mass = molar_mass(comp)
    problems, warnings = [], []
    # occupancy
    partial = sorted({(el, round(occ, 3)) for el, _, occ in sites if occ < 0.999})
    if partial: warnings.append(f"partial occupancies present {partial[:4]}: distances and density treat them as written")
    # distances (full-occupancy sites)
    close = []
    if len(sites) > 1:
        d, who = min_distances(L, sites)
        for i, (el, _, _) in enumerate(sites):
            e2 = sites[who[i]][0]
            ratio = d[i] / (cov(el) + cov(e2))
            if ratio < min_ratio: close.append({"site": i, "element": el, "neighbour": e2, "distance": round(float(d[i]), 3), "ratio_to_sum_of_covalent_radii": round(float(ratio), 3)})
        dmin = float(d.min())
    else:
        dmin = None
    if close: problems.append(f"{len(close)} site(s) closer than {min_ratio} x the sum of covalent radii, e.g. {close[0]}")
    # charge
    sols, how = charge_balance({e: v for e, v in comp.items()})
    if how in ("intermetallic", "elemental", "organic"): charge = {"status": "not applicable", "note": {"organic": "organic or hybrid framework: carbon and nitrogen have mixed oxidation states, so a per-element balance is meaningless"}.get(how, "elemental or metallic composition")}
    elif sols: charge = {"status": "balanced" if how == "common" else "balanced only with uncommon oxidation states", "example": sols[0]}
    else:
        charge = {"status": "unbalanced"}; problems.append("no combination of known oxidation states makes the composition charge neutral")
    if charge["status"].startswith("balanced only"): warnings.append("charge balance needs uncommon oxidation states")
    # density
    dens = mass / (vol * AVOGADRO * 1e-24) if vol > 0 else float("nan")
    if not (0.3 <= dens <= 25): problems.append(f"density {dens:.2f} g/cm3 is outside 0.3-25")
    # cell
    cp = cell_params(L); lens = [cp["a"], cp["b"], cp["c"]]
    if min(lens) < 1.5: problems.append(f"cell length {min(lens):.2f} A is shorter than any bond")
    if max(lens) / min(lens) > 12: warnings.append("very elongated cell (axis ratio > 12)")
    ang = [cp["alpha"], cp["beta"], cp["gamma"]]
    if min(ang) < 20 or max(ang) > 160: warnings.append("extreme cell angles; consider a reduced cell")
    return {"name": st["name"], "formula": fmt_formula(reduced(comp)), "sites": len(sites), "volume_A3": round(vol, 3), "volume_per_atom_A3": round(vol / sum(comp.values()), 3),
            "density_g_cm3": round(dens, 3), "min_distance_A": None if dmin is None else round(dmin, 3), "cell": {k: round(v, 4) for k, v in cp.items()},
            "charge": charge, "close_contacts": close[:5], "problems": problems, "warnings": warnings, "valid": not problems}


def cov(el):
    r = ELEMENTS[el]["r_atomic"]
    return {"H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "F": 0.57, "Cl": 1.02, "Br": 1.20, "I": 1.39, "S": 1.05, "P": 1.07, "Si": 1.11, "B": 0.84}.get(el, (r * 0.95 if r else 1.4) if ELEMENTS[el]["block"] != "d" else 1.3 * (r or 1.35) / 1.35)


# ---------------------------------------------------------------- prototypes
PROTOS = {
    "fcc": (1, "A1 face-centred cubic metal", lambda a, c: ([[a, 0, 0], [0, a, 0], [0, 0, a]], [(0, (0, 0, 0)), (0, (.5, .5, 0)), (0, (.5, 0, .5)), (0, (0, .5, .5))])),
    "bcc": (1, "A2 body-centred cubic metal", lambda a, c: ([[a, 0, 0], [0, a, 0], [0, 0, a]], [(0, (0, 0, 0)), (0, (.5, .5, .5))])),
    "hcp": (1, "A3 hexagonal close-packed metal (c/a defaults to 1.633)", lambda a, c: (lattice(a, a, c or 1.633 * a, 90, 90, 120), [(0, (1 / 3, 2 / 3, .25)), (0, (2 / 3, 1 / 3, .75))])),
    "diamond": (1, "A4 diamond / silicon / germanium", lambda a, c: ([[a, 0, 0], [0, a, 0], [0, 0, a]], [(0, f) for f in [(0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5), (.25, .25, .25), (.75, .75, .25), (.75, .25, .75), (.25, .75, .75)]])),
    "rocksalt": (2, "B1 rock salt (NaCl, MgO, PbS)", lambda a, c: ([[a, 0, 0], [0, a, 0], [0, 0, a]], [(0, f) for f in [(0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)]] + [(1, f) for f in [(.5, 0, 0), (0, .5, 0), (0, 0, .5), (.5, .5, .5)]])),
    "cscl": (2, "B2 caesium chloride (CsCl, NiAl, FeAl)", lambda a, c: ([[a, 0, 0], [0, a, 0], [0, 0, a]], [(0, (0, 0, 0)), (1, (.5, .5, .5))])),
    "zincblende": (2, "B3 zinc blende (GaAs, ZnS, SiC)", lambda a, c: ([[a, 0, 0], [0, a, 0], [0, 0, a]], [(0, f) for f in [(0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)]] + [(1, f) for f in [(.25, .25, .25), (.75, .75, .25), (.75, .25, .75), (.25, .75, .75)]])),
    "fluorite": (2, "C1 fluorite (CaF2, CeO2; formula A B2)", lambda a, c: ([[a, 0, 0], [0, a, 0], [0, 0, a]], [(0, f) for f in [(0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)]] + [(1, (x, y, z)) for x in (.25, .75) for y in (.25, .75) for z in (.25, .75)])),
    "perovskite": (3, "cubic perovskite ABX3 (SrTiO3, BaTiO3); species order A B X", lambda a, c: ([[a, 0, 0], [0, a, 0], [0, 0, a]], [(0, (0, 0, 0)), (1, (.5, .5, .5)), (2, (.5, .5, 0)), (2, (.5, 0, .5)), (2, (0, .5, .5))])),
    "wurtzite": (2, "B4 wurtzite (ZnO, GaN, AlN); c/a defaults to 1.633", lambda a, c: (lattice(a, a, c or 1.633 * a, 90, 90, 120), [(0, (1 / 3, 2 / 3, 0)), (0, (2 / 3, 1 / 3, .5)), (1, (1 / 3, 2 / 3, .375)), (1, (2 / 3, 1 / 3, .875))])),
}


def build_proto(name, species, a, c=None):
    if name not in PROTOS: raise ValueError(f"unknown prototype '{name}' (run 'list')")
    k, _, fn = PROTOS[name]
    if len(species) != k: raise ValueError(f"{name} needs {k} species, got {len(species)}")
    for s in species:
        if s not in ELEMENTS: raise ValueError(f"unknown element '{s}'")
    if a <= 0: raise ValueError("--a must be positive")
    L, rows = fn(a, c)
    return L, [(species[i], list(f), 1.0) for i, f in rows]


def compare(p1, p2):
    A, B = analyse(p1), analyse(p2)
    out = {"formula": [A["formula"], B["formula"]], "same_reduced_formula": A["formula"] == B["formula"],
           "volume_per_atom_A3": [A["volume_per_atom_A3"], B["volume_per_atom_A3"]],
           "volume_per_atom_diff_pct": round(100 * (B["volume_per_atom_A3"] - A["volume_per_atom_A3"]) / A["volume_per_atom_A3"], 3),
           "density_g_cm3": [A["density_g_cm3"], B["density_g_cm3"]], "cell": {k: [A["cell"][k], B["cell"][k]] for k in A["cell"]}}
    out["lattice_param_max_diff_pct"] = round(max(abs(100 * (B["cell"][k] - A["cell"][k]) / A["cell"][k]) for k in ("a", "b", "c")), 3)
    return out


def symmetry(path, symprec=0.01):
    try: import spglib
    except ImportError: raise ValueError("spglib is required: pip install spglib")
    st = structure(path); zs = {e: i for i, e in enumerate(sorted({s[0] for s in st["sites"]}), 1)}
    cell = (st["lattice"], [s[1] for s in st["sites"]], [zs[s[0]] for s in st["sites"]])
    ds = spglib.get_symmetry_dataset(cell, symprec=symprec)
    if ds is None: raise ValueError("spglib could not determine the symmetry")
    g = lambda k: ds[k] if isinstance(ds, dict) else getattr(ds, k)
    return {"space_group": g("international"), "number": int(g("number")), "n_operations": len(g("rotations")), "symprec": symprec}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("formula"); s.add_argument("formula"); s.add_argument("--charge", action="store_true")
    s = sub.add_parser("parse"); s.add_argument("cif")
    s = sub.add_parser("validate"); s.add_argument("cif"); s.add_argument("--min-ratio", type=float, default=0.6)
    s = sub.add_parser("proto"); s.add_argument("name"); s.add_argument("species", nargs="+"); s.add_argument("--a", type=float, required=True); s.add_argument("--c", type=float); s.add_argument("--out", required=True)
    s = sub.add_parser("compare"); s.add_argument("a"); s.add_argument("b")
    s = sub.add_parser("symmetry"); s.add_argument("cif"); s.add_argument("--symprec", type=float, default=0.01)
    sub.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "formula":
        comp = parse_formula(a.formula); tot = sum(comp.values()); m = molar_mass(comp)
        out = {"formula": fmt_formula(comp), "reduced": fmt_formula(reduced(comp)), "atoms_per_formula_unit": tot, "molar_mass_g_mol": round(m, 4),
               "atomic_fraction": {e: round(v / tot, 5) for e, v in comp.items()}, "mass_fraction": {e: round(ELEMENTS[e]["mass"] * v / m, 5) for e, v in comp.items()}}
        if a.charge:
            sols, how = charge_balance(comp); out["charge_balance"] = {"status": how, "assignments": sols[:5]}
        print(json.dumps(out, indent=1))
    elif a.cmd == "parse":
        st = structure(a.cif); comp = {}
        for el, _, occ in st["sites"]: comp[el] = comp.get(el, 0) + occ
        print(json.dumps({"name": st["name"], "formula": fmt_formula(reduced(comp)), "n_sites": len(st["sites"]), "cell": {k: round(v, 4) for k, v in cell_params(st["lattice"]).items()},
                          "volume_A3": round(volume(st["lattice"]), 4), "sites": [{"element": e, "frac": [round(x, 5) for x in f], "occ": o} for e, f, o in st["sites"][:60]]}, indent=1))
    elif a.cmd == "validate": r = analyse(a.cif, a.min_ratio); print(json.dumps(r, indent=1)); sys.exit(0 if r["valid"] else 1)
    elif a.cmd == "proto":
        L, sites = build_proto(a.name, a.species, a.a, a.c); write_cif(a.out, f"{a.name}_{''.join(a.species)}", L, sites)
        print(json.dumps({"written": a.out, "prototype": a.name, "sites": len(sites)}))
    elif a.cmd == "compare": print(json.dumps(compare(a.a, a.b), indent=1))
    elif a.cmd == "symmetry": print(json.dumps(symmetry(a.cif, a.symprec)))
    else:
        for k, (n, d, _) in PROTOS.items(): print(f"  {k:11s} {n} species  {d}")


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
