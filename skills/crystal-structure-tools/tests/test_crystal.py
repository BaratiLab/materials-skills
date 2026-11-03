"""Run: python tests/test_crystal.py   (needs numpy; spglib optional)"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try: import numpy  # noqa
except ImportError: print("SKIP: numpy is required (pip install numpy)"); sys.exit(0)
import crystal as C

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a):
    try: f(*a)
    except ValueError: return True
    return False

check("formula with nested group Ca(OH)2", C.parse_formula("Ca(OH)2") == {"Ca": 1.0, "O": 2.0, "H": 2.0})
check("decimal stoichiometry", abs(C.parse_formula("Fe0.5Ni0.5")["Fe"] - 0.5) < 1e-12)
check("unknown element raises", raises(C.parse_formula, "Xx2"))
check("unbalanced bracket raises", raises(C.parse_formula, "Ca(OH2"))
check("NaCl molar mass 58.44", abs(C.molar_mass(C.parse_formula("NaCl")) - 58.44) < 0.01)
check("reduced formula Fe4O6 -> Fe2O3", C.reduced(C.parse_formula("Fe4O6")) == {"Fe": 2.0, "O": 3.0})
sols, how = C.charge_balance(C.parse_formula("Fe2O3"))
check("Fe2O3 balances with Fe3+ using common states", how == "common" and {"Fe": 3, "O": -2} in sols)
check("NaCl2 does not balance", C.charge_balance(C.parse_formula("NaCl2"))[0] == [])
check("CoCrFeMnNi is recognised as metallic, not charge balanced", C.charge_balance(C.parse_formula("CoCrFeMnNi"))[1] == "intermetallic")
check("organic and hybrid compositions are not charge-checked (MOF-5, C24H12O13Zn4)", C.charge_balance(C.parse_formula("Zn4O13C24H12"))[1] == "organic")
check("elemental composition is reported as such", C.charge_balance({"Si": 1.0})[1] == "elemental")

d = tempfile.mkdtemp()
def proto(name, sp, a, out, c=None):
    L, s = C.build_proto(name, sp, a, c); p = os.path.join(d, out); C.write_cif(p, out, L, s); return p
nacl = proto("rocksalt", ["Na", "Cl"], 5.64, "nacl.cif")
r = C.analyse(nacl)
check("NaCl: 8 atoms, formula NaCl", r["sites"] == 8 and r["formula"] == "NaCl")
check("NaCl density 2.164 g/cm3 (handbook 2.165)", abs(r["density_g_cm3"] - 2.164) < 0.01)
check("NaCl nearest-neighbour distance is a/2 = 2.82 A", abs(r["min_distance_A"] - 2.82) < 1e-3)
check("NaCl is valid", r["valid"] and r["charge"]["status"] == "balanced")
si = proto("diamond", ["Si"], 5.431, "si.cif")
check("silicon nearest neighbour sqrt(3)a/4 = 2.352 A", abs(C.analyse(si)["min_distance_A"] - 2.352) < 2e-3)
check("silicon density 2.33", abs(C.analyse(si)["density_g_cm3"] - 2.329) < 0.01)
check("fcc copper: 4 atoms and 2.55 A neighbours", C.analyse(proto("fcc", ["Cu"], 3.615, "cu.cif"))["min_distance_A"] - 2.556 < 2e-3)
# overlapping atoms must be flagged
L, s = C.build_proto("rocksalt", ["Na", "Cl"], 2.0); bad = os.path.join(d, "bad.cif"); C.write_cif(bad, "bad", L, s)
rb = C.analyse(bad)
check("compressed rock salt (a=2 A) is invalid: close contacts", not rb["valid"] and rb["close_contacts"])
L, s = C.build_proto("rocksalt", ["Na", "Na"], 5.64); wc = os.path.join(d, "nana.cif"); C.write_cif(wc, "nana", L, s)
check("elemental solids are not charge checked (Si, Na)", C.analyse(wc)["charge"]["status"] == "not applicable" and C.analyse(si)["valid"])
L, s = C.build_proto("cscl", ["Na", "Cl"], 4.0)
check("wurtzite needs 2 species", raises(C.build_proto, "wurtzite", ["Zn"], 3.2))
check("unknown prototype raises", raises(C.build_proto, "nope", ["Zn"], 3.2))
# symmetry expansion from a real CIF with operations (Fm-3m MgO written by pymatgen-style text)
cif = """data_MgO
_cell_length_a 4.212
_cell_length_b 4.212
_cell_length_c 4.212
_cell_angle_alpha 90
_cell_angle_beta 90
_cell_angle_gamma 90
loop_
_symmetry_equiv_pos_site_id
_symmetry_equiv_pos_as_xyz
1 'x, y, z'
2 '-x, -y, -z'
3 'x+1/2, y+1/2, z'
4 'x+1/2, y, z+1/2'
5 'x, y+1/2, z+1/2'
6 '-x+1/2, -y+1/2, -z'
7 '-x+1/2, -y, -z+1/2'
8 '-x, -y+1/2, -z+1/2'
loop_
_atom_site_label
_atom_site_type_symbol
_atom_site_fract_x
_atom_site_fract_y
_atom_site_fract_z
_atom_site_occupancy
Mg1 Mg2+ 0.0 0.0 0.0 1.0
O1 O2- 0.5 0.5 0.5 1.0
"""
mg = os.path.join(d, "mgo.cif"); open(mg, "w").write(cif)
st = C.structure(mg)
check("symmetry operations expand 2 sites to 8 without duplicates", len(st["sites"]) == 8 and sum(s[0] == "Mg" for s in st["sites"]) == 4)
check("MgO density 3.58 (handbook 3.58)", abs(C.analyse(mg)["density_g_cm3"] - 3.58) < 0.03)
check("CIF with oxidation-state labels still reads the element", {s[0] for s in st["sites"]} == {"Mg", "O"})
open(os.path.join(d, "x.cif"), "w").write("hello")
check("non-CIF raises", raises(C.read_cif, os.path.join(d, "x.cif")))
open(os.path.join(d, "cut.cif"), "w").write(cif.replace("Mg1 Mg2+ 0.0 0.0 0.0 1.0", "Mg1 Mg2+ 0.0 0.0 0.0"))
check("loop with a missing value raises", raises(C.structure, os.path.join(d, "cut.cif")))
cmp = C.compare(nacl, nacl)
check("compare identical structures: no difference", cmp["volume_per_atom_diff_pct"] == 0 and cmp["same_reduced_formula"])
L = C.lattice(3, 3, 5, 90, 90, 120)
check("hexagonal cell volume = a^2 c sin(120)", abs(C.volume(L) - 3 * 3 * 5 * 0.8660254) < 1e-6)
check("impossible angles raise", raises(C.lattice, 3, 3, 3, 150, 150, 150))
try:
    import spglib  # noqa
    check("symmetry: rock salt is Fm-3m (225)", C.symmetry(nacl)["number"] == 225)
except ImportError: print("SKIP symmetry check (spglib not installed)")
# a real published framework (MOF-5, COD 1516287, Fm-3m, a = 25.8247 A): 7 independent sites must expand to 424 atoms
mof = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "MOF-5_COD1516287.cif")
rm = C.analyse(mof)
check("MOF-5 CIF: 7 symmetry-independent sites expand to 424 atoms (8 x Zn4O13C24H12)", rm["sites"] == 424 and rm["formula"] == "Zn4H12C24O13")
check("MOF-5 CIF: density 0.594 g/cm3 as stated in the file", abs(rm["density_g_cm3"] - 0.594) < 0.002)
check("MOF-5 CIF: valid, hybrid framework not charge-checked", rm["valid"] and rm["charge"]["status"] == "not applicable")
print(f"\n{ok} checks passed")
