"""Run: python tests/test_membrane.py   (needs numpy)"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try: import numpy as np
except ImportError: print("SKIP: numpy is required (pip install numpy)"); sys.exit(0)
import membrane as M

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

pos, (lx, ly) = M.graphene_sheet(8, 5)
check("graphene cell holds 4 atoms per block (8 x 5 x 4 = 160)", len(pos) == 160)
dd = np.linalg.norm(pos[:, None, :2] - pos[None, :, :2], axis=2); dd[dd < 1e-9] = 9
check("nearest-neighbour C-C distance is 1.42 A", abs(dd.min() - 1.42) < 1e-9)
check("cell edges are 8 x 1.42 sqrt(3) and 5 x 4.26", abs(lx - 8 * 1.42 * 3 ** 0.5) < 1e-9 and abs(ly - 5 * 3 * 1.42) < 1e-9)
c = (lx / 2, ly / 2); prev_d = prev_a = -1
for r in (3.0, 4.0, 5.0, 6.0):
    p = M.carve_pore(pos, c, r); d = M.effective_diameter(p, c); a = M.pore_area(p, c)
    check(f"carve radius {r} A: pore grows monotonically (d={d:.2f}, area={a:.1f})", d > prev_d and a > prev_a); prev_d, prev_a = d, a
    check(f"carve radius {r} A: opening area >= area of the inscribed circle", a >= math.pi * (d / 2) ** 2 * 0.98)
    check(f"carve radius {r} A: every removed atom was inside the radius", len(p) == len(pos) - int((np.linalg.norm(pos[:, :2] - np.array(c), axis=1) < r).sum()))
s = M.sieve(6.0)
byname = {i["species"]: i for i in s["ions"]}
check("a 6 A pore passes water", s["water_passes"])
check("a 6 A pore excludes hydrated Na+ (7.16 A) and Cl- (6.64 A)", not byname["Na+"]["passes_hydrated"] and not byname["Cl-"]["passes_hydrated"])
check("but dehydrated ions would fit", byname["Na+"]["passes_if_dehydrated"])
check("a 2.5 A pore is closed to water", M.sieve(2.5)["verdict"] == "pore closed to water")
check("a 10 A pore lets hydrated ions through", "poor rejection" in M.sieve(10.0)["verdict"])
check("ion order: Mg2+ is the most strongly hydrated of the table", max(M.ION["hydrated_radius_A"], key=M.ION["hydrated_radius_A"].get) == "Mg2+")
check("unknown ion raises", raises(M.sieve, 6.0, ["Xx+"]))

vw = 18.015 / 0.997 * 1e-3 / 6.02214076e23
rows = [{"water": 250, "ion": 0}, {"water": 250, "ion": 1}, {"water": 250, "ion": 0}, {"water": 250, "ion": 0}]
f = M.flux(rows, area_nm2=4.0, time_ns=10.0, dp_bar=100.0, c_feed_molar=0.6)
expected = 1000 * vw / (4e-18 * 10e-9 / 3600) / 100
check("permeance = V / (A t dP) with V from the water molecule count", abs(f["permeance_L_m2_h_bar"] - expected) / expected < 1e-3)
c_p = 1 / 6.02214076e23 / (1000 * vw)
check("rejection = 1 - c_perm / c_feed from counted ions", abs(f["rejection"] - (1 - c_p / 0.6)) < 1e-3)
check("block uncertainty is reported", f["n_blocks"] == 4 and f["permeance_block_sd"] >= 0)
check("explicit permeate concentration overrides counting", M.flux(rows, 4.0, 10.0, 100.0, 0.6, c_perm_molar=0.06)["rejection"] == 0.9)
check("more water crossings means more permeance", M.flux([{"water": 500, "ion": 0}] * 4, 4.0, 10.0, 100.0, 0.6)["permeance_L_m2_h_bar"] > f["permeance_L_m2_h_bar"])
check("too few rows raise", raises(M.flux, rows[:2], 4.0, 10.0, 100.0, 0.6))
check("non-positive area raises", raises(M.flux, rows, 0.0, 10.0, 100.0, 0.6))
check("convert: 5000 L/m2/h at 100 bar = 50 L/m2/h/bar", abs(M.convert(5000, 100)["permeance_L_m2_h_bar"] - 50) < 1e-9)
print(f"\n{ok} checks passed")
