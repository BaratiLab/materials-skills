"""Run: python tests/test_lint.py   (standard library only)"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import lint as L

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def has(r, key, text): return any(text in m for m in r[key])

GOOD = "SYSTEM = Cu relax\nENCUT = 520\nPREC = Accurate\nEDIFF = 1E-6\nEDIFFG = -0.01\nIBRION = 2\nISIF = 3\nNSW = 80\nISMEAR = 1\nSIGMA = 0.2\nNELM = 100\nALGO = Normal\n"
r = L.lint_incar(GOOD, "relax", enmax=400)
check("a sound relaxation INCAR has no errors", r["ok"] and not r["errors"])
check("tags are parsed with comments stripped", L.parse_incar("ENCUT = 400 # eV\nISMEAR=0; SIGMA=0.05")["SIGMA"] == "0.05")
check("relax with NSW = 0 is an error", has(L.lint_incar(GOOD.replace("NSW = 80", "NSW = 0"), "relax"), "errors", "NSW = 0"))
check("NSW > 0 with IBRION = -1 is an error", has(L.lint_incar(GOOD.replace("IBRION = 2", "IBRION = -1"), "relax"), "errors", "IBRION = -1"))
check("positive EDIFFG on a relaxation is flagged", has(L.lint_incar(GOOD.replace("EDIFFG = -0.01", "EDIFFG = 0.001"), "relax"), "warnings", "EDIFFG > 0"))
check("loose EDIFF on a relaxation is flagged", has(L.lint_incar(GOOD.replace("1E-6", "1E-3"), "relax"), "warnings", "EDIFF"))
check("ENCUT below ENMAX is an error", has(L.lint_incar(GOOD.replace("520", "300"), "relax", enmax=400), "errors", "below ENMAX"))
check("cell relaxation needs 1.3 x ENMAX", has(L.lint_incar(GOOD.replace("520", "420"), "relax", enmax=400), "warnings", "1.3 x ENMAX"))
check("ISPIN = 2 without MAGMOM is flagged", has(L.lint_incar(GOOD + "ISPIN = 2\n", "relax"), "warnings", "MAGMOM"))
check("MAGMOM without ISPIN = 2 is flagged", has(L.lint_incar(GOOD + "MAGMOM = 5 5\n", "relax"), "warnings", "ignored"))
check("Gaussian smearing with large SIGMA is flagged", has(L.lint_incar(GOOD.replace("ISMEAR = 1", "ISMEAR = 0").replace("SIGMA = 0.2", "SIGMA = 0.3"), "relax"), "warnings", "Gaussian"))
check("tetrahedron smearing in a relaxation is flagged", has(L.lint_incar(GOOD.replace("ISMEAR = 1", "ISMEAR = -5"), "relax"), "warnings", "tetrahedron"))
check("LDAU without U values is an error", has(L.lint_incar(GOOD + "LDAU = .TRUE.\nLDAUL = 2 -1\n", "relax"), "errors", "LDAUU"))
check("LDAU arrays of different length are an error", has(L.lint_incar(GOOD + "LDAU = .TRUE.\nLDAUL = 2 -1\nLDAUU = 3.9\nLDAUJ = 0 0\n", "relax"), "errors", "different lengths"))
check("a static run with ions moving is flagged", has(L.lint_incar(GOOD, "static"), "warnings", "ions will move"))
check("MD needs IBRION = 0", has(L.lint_incar(GOOD + "POTIM = 1\n", "md"), "errors", "IBRION = 0"))
check("MD with a large time step is flagged", has(L.lint_incar("IBRION = 0\nNSW = 5000\nPOTIM = 5\nSMASS = 0\nENCUT = 400\n", "md"), "warnings", "POTIM"))
check("an empty file is not an INCAR", not L.lint_incar("hello world", "relax")["ok"])

SI = """Si
5.431
0.0 0.5 0.5
0.5 0.0 0.5
0.5 0.5 0.0
Si
2
Direct
0.0 0.0 0.0
0.25 0.25 0.25
"""
p = L.lint_poscar(SI)
check("silicon primitive POSCAR: volume 40.0 A3 (a^3/4), 2 atoms", p["ok"] and abs(p["volume_A3"] - 5.431 ** 3 / 4) < 1e-3 and p["atoms"] == 2)
check("silicon nearest-neighbour distance 2.352 A", abs(p["shortest_distance_A"] - 2.352) < 0.002)
check("overlapping atoms are an error", not L.lint_poscar(SI.replace("0.25 0.25 0.25", "0.01 0.0 0.0"))["ok"])
check("a missing species line is warned", has(L.lint_poscar(SI.replace("Si\n2", "2")), "warnings", "VASP 4"))
check("a wrong scale factor shows up in volume per atom", has(L.lint_poscar(SI.replace("5.431", "15.431")), "warnings", "volume per atom"))
check("a truncated file is rejected", not L.lint_poscar("short")["ok"])
b = L.recip_lengths(L.parse_poscar(SI)["lattice"])
check("fcc primitive reciprocal lengths are 2 pi sqrt(3) / a", all(abs(x - 2 * math.pi * math.sqrt(3) / 5.431) < 1e-6 for x in b))
KP = "Automatic\n0\nGamma\n8 8 8\n0 0 0\n"
k = L.lint_kpoints(KP, SI)
check("8x8x8 grid for silicon: 512 points, spacing 0.25 1/A, fine for a semiconductor", k["ok"] and k["total_kpoints"] == 512 and not k["warnings"] and abs(k["spacing_1_per_A"][0] - 0.25) < 0.01)
check("the same grid is slightly too coarse for a metal (0.2505 > 0.25 1/A)", has(L.lint_kpoints(KP, SI, metal=True), "warnings", "metal"))
check("a 2x2x2 grid is flagged", has(L.lint_kpoints(KP.replace("8 8 8", "2 2 2"), SI), "warnings", "k-point spacing"))
check("a non-positive grid is an error", not L.lint_kpoints(KP.replace("8 8 8", "0 8 8"), SI)["ok"])

LMP = """units metal
boundary p p p
atom_style atomic
read_data cu.data
pair_style eam/alloy
pair_coeff * * Cu.eam.alloy Cu
minimize 1e-6 1e-8 1000 10000
velocity all create 300 4928 dist gaussian
timestep 0.002
fix 1 all nvt temp 300 300 0.1
thermo 100
run 10000
"""
l = L.lint_lammps(LMP)
check("a sound LAMMPS input has no errors", l["ok"] and l["steps"] == 10000 and l["units"] == "metal")
check("pair_coeff before pair_style is an error", not L.lint_lammps(LMP.replace("pair_style eam/alloy\npair_coeff * * Cu.eam.alloy Cu", "pair_coeff * * Cu.eam.alloy Cu\npair_style eam/alloy"))["ok"])
check("units after read_data is an error", not L.lint_lammps(LMP.replace("units metal\n", "").replace("read_data cu.data", "read_data cu.data\nunits metal"))["ok"])
check("no run or minimize is an error", not L.lint_lammps(LMP.replace("run 10000", "").replace("minimize 1e-6 1e-8 1000 10000", ""))["ok"])
check("a 5 fs step in metal units is flagged", has(L.lint_lammps(LMP.replace("timestep 0.002", "timestep 0.01")), "warnings", "timestep"))
check("two ensembles at once is an error", not L.lint_lammps(LMP + "fix 2 all npt temp 300 300 0.1 iso 1 1 1\nrun 100\n")["ok"])
check("real units above 2 fs without SHAKE is an error", not L.lint_lammps(LMP.replace("units metal", "units real").replace("timestep 0.002", "timestep 4.0"))["ok"])
check("missing thermo is warned", has(L.lint_lammps(LMP.replace("thermo 100\n", "")), "warnings", "thermo"))
check("no atoms defined is an error", not L.lint_lammps("units metal\npair_style lj/cut 8\nrun 10\n")["ok"])

rows = [{"encut": str(x), "e": str(v)} for x, v in [(200, -3.50), (300, -3.620), (400, -3.6425), (500, -3.6431), (600, -3.6432), (700, -3.6432)]]
c = L.convergence(rows, "encut", "e", 0.001)
check("convergence: finds the first cutoff within 1 meV of the largest", c["ok"] and c["converged_at"] == 400)
check("convergence: tighter tolerance moves the answer", L.convergence(rows, "encut", "e", 0.00015)["converged_at"] == 500)
check("convergence: a series still changing at its end is an error", has(L.convergence(rows[:3], "encut", "e", 0.0001), "errors", "not converged"))
check("convergence: a flat-then-jump series is an error", not L.convergence([{"encut": "1", "e": "0"}, {"encut": "2", "e": "0"}, {"encut": "3", "e": "5"}], "encut", "e", 0.1)["ok"])
try: L.convergence(rows[:2], "encut", "e", 0.1); raised = False
except ValueError: raised = True
check("convergence needs at least three points", raised)
print(f"\n{ok} checks passed")
