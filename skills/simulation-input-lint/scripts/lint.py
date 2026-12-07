#!/usr/bin/env python3
"""Lint inputs to atomistic simulations before an agent submits them (standard library only).

  incar        python lint.py incar INCAR [--task relax|static|md|dos]      VASP INCAR: tags that contradict each other or the task
  kpoints      python lint.py kpoints KPOINTS --poscar POSCAR [--metal]      grid density per reciprocal angstrom and total k-points
  poscar       python lint.py poscar POSCAR                                   cell, counts, volume, shortest distance
  lammps       python lint.py lammps in.lammps                                command order, units, timestep, ensemble mixing
  convergence  python lint.py convergence series.csv --x encut --y energy_per_atom [--tol 0.001]    first converged point and the margin

Each command prints JSON with `errors` (will fail or give nonsense), `warnings` (suspicious) and `notes`, and exits 1 when there are errors. The rules are the ones
experienced users apply by eye; they cannot know your pseudopotentials, so ENCUT is judged against typical values unless you pass --enmax.
"""
import argparse, csv, json, math, re, sys


def result(errors, warnings, notes, **extra):
    return {"ok": not errors, "errors": errors, "warnings": warnings, "notes": notes, **extra}


def parse_incar(text):
    tags = {}
    for raw in text.splitlines():
        line = re.split(r"[#!]", raw, 1)[0].strip()
        for part in line.split(";"):
            if "=" in part:
                k, v = part.split("=", 1); tags[k.strip().upper()] = v.strip()
    return tags


def _f(tags, k, default=None):
    try: return float(tags[k].replace("d", "e").replace("D", "e").split()[0])
    except (KeyError, ValueError, IndexError): return default


def lint_incar(text, task="relax", enmax=None):
    t = parse_incar(text); E, W, N = [], [], []
    if not t: return result(["no tags found: is this an INCAR?"], [], [])
    encut = _f(t, "ENCUT"); ediff = _f(t, "EDIFF", 1e-4); ediffg = _f(t, "EDIFFG"); nsw = int(_f(t, "NSW", 0)); ibrion = int(_f(t, "IBRION", -1 if nsw == 0 else 0)); isif = int(_f(t, "ISIF", 2))
    ismear = int(_f(t, "ISMEAR", 1)); sigma = _f(t, "SIGMA", 0.2); ispin = int(_f(t, "ISPIN", 1)); nelm = int(_f(t, "NELM", 60))
    if encut is None: W.append("ENCUT not set: VASP uses the largest ENMAX in the POTCAR, which is not recorded in the input; set it explicitly for reproducibility")
    elif enmax and encut < 1.0 * enmax: E.append(f"ENCUT {encut:g} is below ENMAX {enmax:g} of the POTCAR")
    elif enmax and isif >= 3 and encut < 1.3 * enmax: W.append(f"cell relaxation (ISIF={isif}) needs ENCUT >= 1.3 x ENMAX = {1.3 * enmax:g}; Pulay stress otherwise")
    elif encut is not None and encut < 300: W.append(f"ENCUT {encut:g} eV is low for most pseudopotentials (typical 400-600 eV)")
    if isif >= 3 and encut is not None and encut < 450 and not enmax: W.append("cell relaxation: use a plane-wave cutoff well above the POTCAR ENMAX (about 1.3 x) or restart the relaxation to remove Pulay stress")
    if task in ("relax",) and nsw == 0: E.append("task is relax but NSW = 0: no ionic steps will be taken")
    if task in ("static", "dos") and nsw > 0: W.append(f"task is {task} but NSW = {nsw}: ions will move")
    if nsw > 0 and ibrion == -1: E.append("NSW > 0 with IBRION = -1: ions are not updated; set IBRION = 2 (CG) or 1 (RMM-DIIS)")
    if nsw > 0 and ediffg is not None and ediffg > 0 and task == "relax": W.append("EDIFFG > 0 stops on energy change; a negative value (e.g. -0.02) converges on forces, which is usually what you want")
    if nsw > 0 and task == "relax" and ediffg is None: W.append("EDIFFG not set: default 10 x EDIFF energy criterion; set a force criterion such as -0.02")
    if nsw > 0 and ediff > 1e-5 and task == "relax": W.append(f"EDIFF {ediff:g} is loose for relaxations; use 1e-5 or tighter so forces are meaningful")
    if task in ("static", "dos") and ediff > 1e-5: W.append(f"EDIFF {ediff:g}: use 1e-6 for final energies and DOS")
    if ismear == -5 and nsw > 0: W.append("ISMEAR = -5 (tetrahedron) is not reliable for forces; use it for a final static run, not relaxation")
    if ismear == 0 and sigma > 0.1: W.append(f"ISMEAR = 0 with SIGMA {sigma:g}: Gaussian smearing wants SIGMA <= 0.05-0.1 eV for semiconductors and insulators")
    if ismear in (1, 2) and sigma < 0.05: W.append(f"ISMEAR = {ismear} with SIGMA {sigma:g}: very small smearing for a metal slows convergence")
    if ismear >= 1 and sigma > 0.3: W.append(f"SIGMA {sigma:g} eV is large; entropy term will distort energies (check T*S in OUTCAR is below 1 meV/atom)")
    if ispin == 2 and "MAGMOM" not in t: W.append("ISPIN = 2 without MAGMOM: every atom starts at 1 muB; set initial moments explicitly (and check the result is not stuck in a metastable state)")
    if ispin == 1 and "MAGMOM" in t: W.append("MAGMOM set but ISPIN = 1: the moments are ignored")
    if t.get("LDAU", "").upper().strip(". ") in ("TRUE", "T"):
        lens = {k: len(t[k].split()) for k in ("LDAUL", "LDAUU", "LDAUJ") if k in t}
        for k in ("LDAUL", "LDAUU", "LDAUJ"):
            if k not in t: E.append(f"LDAU = .TRUE. without {k}")
        if len(set(lens.values())) > 1: E.append(f"LDAUL/LDAUU/LDAUJ have different lengths {lens}: one entry per species in POSCAR order")
    if nelm < 40 and task != "md": W.append(f"NELM = {nelm} may stop before the electronic loop converges")
    if t.get("LREAL", "").upper().strip(". ") in ("AUTO", "A", "TRUE", "T", "ON", "O") and task == "static": N.append("LREAL on introduces small errors; use .FALSE. for small cells and final energies")
    if "PREC" in t and t["PREC"].lower() in ("low", "medium"): W.append(f"PREC = {t['PREC']}: use Normal or Accurate for production")
    if task == "md":
        if nsw < 1000: W.append(f"MD with NSW = {nsw} is too short to sample")
        if _f(t, "POTIM") and _f(t, "POTIM") > 3.0: W.append(f"POTIM {t['POTIM']} fs is large for MD (0.5-2 fs; 0.5 with hydrogen)")
        if ibrion != 0: E.append(f"MD needs IBRION = 0 (got {ibrion})")
        if "SMASS" not in t and "MDALGO" not in t: W.append("MD thermostat not set (MDALGO/SMASS)")
    if "ALGO" in t and t["ALGO"].lower() == "fast" and task == "dos": N.append("ALGO = Fast is fine for relaxation; use Normal for final DOS")
    if "NCORE" in t and "NPAR" in t: W.append("NCORE and NPAR are both set; NCORE overrides NPAR")
    return result(E, W, N, tags=len(t))


def parse_poscar(text):
    ln = [l.rstrip() for l in text.splitlines()]
    if len(ln) < 8: raise ValueError("POSCAR too short")
    try: scale = float(ln[1].split()[0])
    except ValueError: raise ValueError("line 2 of POSCAR must be the scale factor")
    L = [[float(x) for x in ln[2 + i].split()[:3]] for i in range(3)]
    k = 5
    names = None
    if not ln[k].split()[0].lstrip("-").isdigit(): names = ln[k].split(); k += 1
    counts = [int(x) for x in ln[k].split()]; k += 1
    if ln[k].strip().lower().startswith("s"): sel = True; k += 1
    else: sel = False
    mode = ln[k].strip().lower()[0]; k += 1
    n = sum(counts); pos = [[float(x) for x in ln[k + i].split()[:3]] for i in range(n)]
    if scale < 0:
        a, b, c = L; v = abs(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])); scale = (abs(scale) / v) ** (1 / 3)
    L = [[scale * x for x in row] for row in L]
    return {"lattice": L, "names": names, "counts": counts, "selective": sel, "cartesian": mode in ("c", "k"), "positions": pos, "scale": scale}


def volume(L):
    a, b, c = L; return abs(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]))


def lint_poscar(text):
    E, W, N = [], [], []
    try: p = parse_poscar(text)
    except (ValueError, IndexError) as e: return result([f"cannot parse POSCAR: {e}"], [], [])
    v = volume(p["lattice"]); n = sum(p["counts"])
    if v < 1e-6: E.append("cell volume is zero")
    if p["names"] is None: W.append("no species line (VASP 4 format): the POTCAR order is the only record of the elements")
    vpa = v / n if n else 0
    if not 5 <= vpa <= 60: W.append(f"volume per atom {vpa:.1f} A3 is outside 5-60 A3: check the scale factor and the cell")
    import itertools
    L = p["lattice"]; frac = p["positions"] if not p["cartesian"] else None
    if frac is None:
        inv = _inv(L); frac = [[sum(c[j] * inv[j][i] for j in range(3)) * p["scale"] / p["scale"] for i in range(3)] for c in p["positions"]]
    dmin = 9e9
    for i in range(n):
        for j in range(i, n):
            for s in itertools.product((-1, 0, 1), repeat=3):
                if i == j and s == (0, 0, 0): continue
                d = [frac[j][k] + s[k] - frac[i][k] for k in range(3)]
                cart = [sum(d[k] * L[k][m] for k in range(3)) for m in range(3)]
                dmin = min(dmin, math.sqrt(sum(x * x for x in cart)))
    if n > 1 and dmin < 0.7: E.append(f"atoms closer than 0.7 A (shortest {dmin:.2f} A)")
    elif n > 1 and dmin < 1.0: W.append(f"shortest interatomic distance {dmin:.2f} A is very short")
    if p["selective"]: N.append("selective dynamics flags present")
    return result(E, W, N, atoms=n, volume_A3=round(v, 3), volume_per_atom_A3=round(vpa, 3), shortest_distance_A=None if n < 2 else round(dmin, 3))


def _inv(m):
    a, b, c = m; det = a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    return [[(b[1] * c[2] - b[2] * c[1]) / det, (a[2] * c[1] - a[1] * c[2]) / det, (a[1] * b[2] - a[2] * b[1]) / det],
            [(b[2] * c[0] - b[0] * c[2]) / det, (a[0] * c[2] - a[2] * c[0]) / det, (a[2] * b[0] - a[0] * b[2]) / det],
            [(b[0] * c[1] - b[1] * c[0]) / det, (a[1] * c[0] - a[0] * c[1]) / det, (a[0] * b[1] - a[1] * b[0]) / det]]


def recip_lengths(L):
    inv = _inv(L); return [2 * math.pi * math.sqrt(sum(inv[i][j] ** 2 for j in range(3))) for i in range(3)]   # |b_i| = 2 pi |column i of inverse|


def lint_kpoints(kp_text, poscar_text, metal=False):
    E, W, N = [], [], []
    lines = [l.strip() for l in kp_text.splitlines()]
    if len(lines) < 4: return result(["KPOINTS too short"], [], [])
    p = parse_poscar(poscar_text); b = recip_lengths(p["lattice"]); mode = lines[2].lower()[0]
    if lines[1].split()[0] == "0" and mode in ("g", "m"):
        grid = [int(x) for x in lines[3].split()[:3]]
        if len(grid) != 3: return result(["cannot read the k-point grid"], [], [])
    elif int(lines[1].split()[0]) > 0: return result([], ["explicit k-point list: density not checked"], [], note="list")
    else: return result(["cannot interpret KPOINTS"], [], [])
    spacing = [bi / g if g else 9e9 for bi, g in zip(b, grid)]
    need = 0.25 if metal else 0.4
    if any(g < 1 for g in grid): E.append("grid entries must be positive")
    elif max(spacing) > need: W.append(f"k-point spacing {max(spacing):.2f} 1/A exceeds {need} for a {'metal' if metal else 'semiconductor or insulator'}; test convergence with a denser grid")
    if mode == "m" and p and any(g % 2 == 0 for g in grid) is False: N.append("Monkhorst-Pack with odd grids is not Gamma-centred in VASP; use Gamma-centred (G) for hexagonal cells")
    if mode == "m" and abs(p["lattice"][0][1]) + abs(p["lattice"][1][0]) > 0.5 and abs(p["lattice"][0][0] - p["lattice"][1][1]) < 1e-1: W.append("hexagonal-looking cell with a Monkhorst-Pack grid breaks symmetry; use a Gamma-centred grid")
    return result(E, W, N, grid=grid, spacing_1_per_A=[round(s, 3) for s in spacing], total_kpoints=grid[0] * grid[1] * grid[2], reciprocal_lengths=[round(x, 3) for x in b])


def lint_lammps(text):
    E, W, N = [], [], []
    cmds = []
    for raw in text.splitlines():
        line = raw.split("#")[0].strip()
        if line: cmds.append(line.split())
    seen = {}
    for i, c in enumerate(cmds): seen.setdefault(c[0], i)
    def first(k): return seen.get(k)
    units = next((c[1] for c in cmds if c[0] == "units"), None)
    if units is None: W.append("no units command: LAMMPS defaults to lj; set units explicitly (metal for solids, real for biomolecules)")
    for k in ("read_data", "read_restart", "create_atoms", "lattice"):
        pass
    if first("units") is not None and first("read_data") is not None and first("units") > first("read_data"): E.append("units must be set before read_data")
    if first("boundary") is not None and first("read_data") is not None and first("boundary") > first("read_data"): E.append("boundary must be set before read_data")
    if first("read_data") is None and first("read_restart") is None and first("create_box") is None: E.append("no read_data, read_restart or create_box: no atoms are defined")
    if first("pair_coeff") is not None and (first("pair_style") is None or first("pair_style") > first("pair_coeff")): E.append("pair_coeff before pair_style")
    if first("pair_style") is None and first("read_restart") is None: E.append("no pair_style: atoms do not interact")
    runs = [c for c in cmds if c[0] == "run"]
    mins = [c for c in cmds if c[0] == "minimize"]
    if not runs and not mins: E.append("no run or minimize command: nothing will be simulated")
    ts = next((float(c[1]) for c in cmds if c[0] == "timestep" and len(c) > 1), None)
    dyn = any(c[0] == "fix" and len(c) > 3 and any(x in c[3] for x in ("nve", "nvt", "npt", "nph", "langevin")) for c in cmds)
    if dyn:
        if ts is None: W.append(f"no timestep: LAMMPS default for units {units or 'lj'} is used")
        elif units == "metal" and ts > 0.005: W.append(f"timestep {ts} ps is large for metal units (typically 0.001-0.002 ps; 0.0005 with hydrogen)")
        elif units == "real" and ts > 2.0: W.append(f"timestep {ts} fs is large for real units without constraints (1-2 fs; use fix shake for 2 fs with bonds to hydrogen)")
        if units == "real" and ts and ts > 2.0 and not any(c[0] == "fix" and len(c) > 3 and c[3] in ("shake", "rattle") for c in cmds): E.append("timestep above 2 fs without fix shake/rattle")
    ens = [c[3] for c in cmds if c[0] == "fix" and len(c) > 3 and c[3] in ("nve", "nvt", "npt", "nph")]
    if "nvt" in ens and "npt" in ens: E.append("fix nvt and fix npt are both defined: two thermostats on the same atoms (unfix one before the next run)") if not any(c[0] == "unfix" for c in cmds) else N.append("nvt and npt both used; unfix is present between them")
    if "nve" in ens and any(x in ens for x in ("nvt", "npt")) and not any(c[0] == "unfix" for c in cmds): W.append("fix nve combined with a thermostat integrates twice; remove nve or use unfix between stages")
    if dyn and not any(c[0] == "velocity" for c in cmds) and not any(c[0] == "fix" and len(c) > 3 and c[3] in ("langevin",) for c in cmds) and first("read_restart") is None: W.append("dynamics start without velocity create: atoms begin at rest (fine only if a thermostat heats them)")
    if dyn and mins == [] and first("read_restart") is None: W.append("no minimize before dynamics: a bad starting structure can blow up the first steps")
    if not any(c[0] == "thermo" for c in cmds): W.append("no thermo command: default output every 0 steps (only first and last)")
    if any(c[0] == "fix" and len(c) > 3 and c[3] == "npt" for c in cmds) and (first("boundary") is not None) and any("f" in c[1:4] for c in cmds if c[0] == "boundary"): W.append("npt with a non-periodic boundary: the box cannot be coupled in that direction")
    nrun = sum(int(c[1]) for c in runs if len(c) > 1 and c[1].isdigit())
    return result(E, W, N, units=units, timestep=ts, steps=nrun, commands=len(cmds))


def convergence(rows, x, y, tol):
    pts = []
    for r in rows:
        try: pts.append((float(r[x]), float(r[y])))
        except (KeyError, ValueError): raise ValueError(f"columns '{x}' and '{y}' must be numeric in every row")
    if len(pts) < 3: raise ValueError("need at least three points")
    pts.sort(); ref = pts[-1][1]; conv = None
    for i, (xv, yv) in enumerate(pts):
        if all(abs(v - ref) <= tol for _, v in pts[i:]): conv = xv; break
    monotone = all(abs(pts[i + 1][1] - ref) <= abs(pts[i][1] - ref) + 1e-12 for i in range(len(pts) - 1))
    last = abs(pts[-1][1] - pts[-2][1])
    E, W = [], []
    if conv is None or last > tol: E.append(f"not converged to {tol:g} by {x} = {pts[-1][0]:g}: the last two points still differ by {last:g}")
    if not monotone: W.append("the error does not decrease monotonically: check for noise or a changing basis")
    return result(E, W, [f"reference = value at largest {x} ({ref:g})"], converged_at=conv, tolerance=tol, last_step_change=round(last, 6), points=len(pts))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("incar"); s.add_argument("file"); s.add_argument("--task", default="relax", choices=["relax", "static", "md", "dos"]); s.add_argument("--enmax", type=float)
    s = sub.add_parser("kpoints"); s.add_argument("file"); s.add_argument("--poscar", required=True); s.add_argument("--metal", action="store_true")
    sub.add_parser("poscar").add_argument("file"); sub.add_parser("lammps").add_argument("file")
    s = sub.add_parser("convergence"); s.add_argument("csv"); s.add_argument("--x", required=True); s.add_argument("--y", required=True); s.add_argument("--tol", type=float, default=0.001)
    a = ap.parse_args()
    if a.cmd == "incar": r = lint_incar(open(a.file).read(), a.task, a.enmax)
    elif a.cmd == "kpoints": r = lint_kpoints(open(a.file).read(), open(a.poscar).read(), a.metal)
    elif a.cmd == "poscar": r = lint_poscar(open(a.file).read())
    elif a.cmd == "lammps": r = lint_lammps(open(a.file).read())
    else: r = convergence(list(csv.DictReader(open(a.csv))), a.x, a.y, a.tol)
    print(json.dumps(r, indent=1)); sys.exit(0 if r["ok"] else 1)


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
