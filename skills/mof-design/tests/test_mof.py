"""Run: python tests/test_mof.py   (needs numpy and scipy; uses real MOF-5 CIFs from the Crystallography Open Database)"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts")); sys.path.insert(0, os.path.join(HERE, "..", "..", "crystal-structure-tools", "scripts"))
try: import numpy, scipy  # noqa
except ImportError: print("SKIP: numpy and scipy are required"); sys.exit(0)
import mof as F, crystal as C

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

d = tempfile.mkdtemp()
# analytic case: one carbon atom per cubic cell of edge L. Largest sphere sits at the body centre: LCD = sqrt(3) L - 2 r; straight channel along an axis: PLD = sqrt(2) L - 2 r
L, r = 8.0, F.VDW["C"]
cif = os.path.join(d, "sc.cif"); C.write_cif(cif, "sc", [[L, 0, 0], [0, L, 0], [0, 0, L]], [("C", [0, 0, 0], 1.0)])
a = F.analyze(cif, spacing=0.2)
check("simple cubic lattice: LCD = sqrt(3) L - 2 r", abs(a["lcd_A"] - (3 ** 0.5 * L - 2 * r)) < 0.35)
check("simple cubic lattice: PLD = sqrt(2) L - 2 r", abs(a["pld_A"] - (2 ** 0.5 * L - 2 * r)) < 0.35)
check("simple cubic lattice: geometric void fraction = 1 - sphere volume / cell", abs(a["void_fraction_geometric"] - (1 - 4 / 3 * 3.14159265 * r ** 3 / L ** 3)) < 0.02)
check("PLD never exceeds LCD", a["pld_A"] <= a["lcd_A"] + 1e-6)
# a closed cage: atoms on a shell around the cell centre block percolation but leave a cavity
atoms = [("C", [0.5 + dx * 0.2, 0.5 + dy * 0.2, 0.5 + dz * 0.2], 1.0) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0)]
big = os.path.join(d, "cage.cif"); C.write_cif(big, "cage", [[14, 0, 0], [0, 14, 0], [0, 0, 14]], atoms)
ac = F.analyze(big, spacing=0.25)
check("a cell with a dense cluster still has a percolating channel around it", ac["pld_A"] > 3)
check("the pore class names micropores below 20 A", ac["pore_class"].startswith("microporous"))

data = os.path.join(HERE, "data"); res = {}
for name in ("MOF-5_COD1516287.cif", "MOF-5_COD1516288.cif", "MOF-5_COD1516289.cif"):
    res[name] = F.analyze(os.path.join(data, name), spacing=0.4)
m = res["MOF-5_COD1516287.cif"]
check("MOF-5: density 0.594 g/cm3 (stated in the CIF)", abs(m["density_g_cm3"] - 0.594) < 0.002)
check("MOF-5: largest cavity 15.1 A (published value ~15 A)", 14.6 < m["lcd_A"] < 15.6)
check("MOF-5: geometric void fraction 0.78-0.84 (published ~0.8)", 0.78 < m["void_fraction_geometric"] < 0.84)
check("MOF-5: pore-limiting diameter is the ~8 A aperture between cages (7-12 A)", 7.0 < m["pld_A"] < 12.0 and m["pld_A"] < m["lcd_A"])
check("MOF-5: Zn is the only metal, 32 per cell", m["metals"] == ["Zn"] and m["metal_atoms_per_cell"]["Zn"] == 32)
check("MOF-5: three published cells (a = 25.77-25.88 A) give consistent LCD within 0.5 A", max(r_["lcd_A"] for r_ in res.values()) - min(r_["lcd_A"] for r_ in res.values()) < 0.5)
check("MOF-5: bigger cell, lower density", res["MOF-5_COD1516289.cif"]["density_g_cm3"] < res["MOF-5_COD1516288.cif"]["density_g_cm3"])
check("probe-accessible fraction is below the geometric one", m["accessible_fraction_probe_1.3A"] < m["void_fraction_geometric"])
fine = F.analyze(os.path.join(data, "MOF-5_COD1516287.cif"), spacing=0.25)
check("finer grid agrees with the coarse one within the stated grid error", abs(fine["lcd_A"] - m["lcd_A"]) < 0.5)
dis = os.path.join(d, "dis.cif"); C.write_cif(dis, "dis", [[8, 0, 0], [0, 8, 0], [0, 0, 8]], [("C", [0, 0, 0], 0.5)])
check("partial occupancy is refused", raises(F.analyze, dis))
print(f"\n{ok} checks passed")
