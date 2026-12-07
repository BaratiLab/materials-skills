"""Run: python tests/test_stability.py   (standard library only)
Hand-checkable fixtures: a binary A-B system with energies chosen so every answer can be done on paper."""
import csv, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import stability as S

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False
def table(rows):
    p = os.path.join(tempfile.mkdtemp(), "p.csv")
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["formula", "energy_per_atom_eV"]); w.writerows(rows)
    return p

check("parse Fe2O3", S.parse("Fe2O3") == {"Fe": 2.0, "O": 3.0})
check("parse Ca(OH)2 expands the group", S.parse("Ca(OH)2") == {"Ca": 1.0, "O": 2.0, "H": 2.0})
check("a malformed formula is refused", raises(S.parse, "fe2o3") and raises(S.parse, "Ca(OH"))
# elements A (E=0) and B (E=0); AB at -0.5, A3B at -0.1, AB3 at +0.1 (above the line)
p = table([("Cu", 0.0), ("Zn", 0.0), ("CuZn", -0.5), ("Cu3Zn", -0.1), ("CuZn3", 0.1)])
f = S.formation(p)["phases"]; fe = {r["formula"]: r["formation_energy_eV_atom"] for r in f}
check("formation energy of the elements is zero", fe["Cu"] == 0 and fe["Zn"] == 0)
check("formation energy of CuZn is its energy minus the element average", abs(fe["CuZn"] + 0.5) < 1e-9)
h = {r["formula"]: r for r in S.hull(p)["results"]}
check("CuZn lies on the hull", h["CuZn"]["on_hull"] and h["CuZn"]["e_above_hull_eV"] == 0)
# Cu3Zn (x_Zn=.25) sits between Cu (0) and CuZn (x=.5, -0.5): hull energy -0.25, so it is 0.15 above
check("Cu3Zn is 0.15 eV/atom above the Cu-CuZn tie line", abs(h["Cu3Zn"]["e_above_hull_eV"] - 0.15) < 1e-9)
check("its decomposition names Cu and CuZn in equal parts", "Cu" in h["Cu3Zn"]["decomposes_to"] and "CuZn" in h["Cu3Zn"]["decomposes_to"])
# CuZn3 (x=.75) between CuZn (-0.5) and Zn (0): hull -0.25, energy +0.1 -> 0.35 above
check("CuZn3 is 0.35 eV/atom above the CuZn-Zn tie line", abs(h["CuZn3"]["e_above_hull_eV"] - 0.35) < 1e-9)
check("the tolerance flag follows e_above_hull", S.hull(p, tol=0.2)["stable_within_tol"] == ["Cu", "Zn", "CuZn", "Cu3Zn"])
check("candidates= limits the output rows", [r["formula"] for r in S.hull(p, ["Cu3Zn"])["results"]] == ["Cu3Zn"])
# a lone candidate with no competing compound is judged against the elements only
p2 = table([("Cu", 0.0), ("Zn", 0.0), ("CuZn", -0.3)]); r2 = S.hull(p2, ["CuZn"])["results"][0]
check("without competitors a negative-formation compound is on the hull", r2["on_hull"])
# ternary: A, B, C at 0; AB at -1; ABC at -0.5 sits above the AB-C line (x=(1/3,1/3,1/3): AB 2/3 + C 1/3 -> -0.667)
p3 = table([("Li", 0), ("Fe", 0), ("O", 0), ("LiFe", -1.0), ("LiFeO", -0.5)])
r3 = {r["formula"]: r for r in S.hull(p3)["results"]}["LiFeO"]
check("ternary: LiFeO is 0.1667 above LiFe + O", abs(r3["e_above_hull_eV"] - (1 / 6)) < 1e-6)
check("a missing element reference is refused", raises(S.formation, table([("Cu", 0.0), ("CuZn", -0.5)])))
check("an unknown candidate is refused", raises(S.hull, p, ["Nope"]))
check("a non-numeric energy is refused", raises(S.formation, table([("Cu", "x")])))
five = [(e, 0.0) for e in ["H", "He", "Li", "Be", "B"]] + [("HHeLiBeB", -1.0)]
check("a candidate with more than four elements is refused", raises(S.hull, table(five), ["HHeLiBeB"]))
mixed = table([("Cu", 0.0), ("Zn", 0.0), ("CuZn", -0.5), ("Na", 0.0), ("Cl", 0.0), ("NaCl", -1.0)])
check("other chemical systems in the same table do not compete or count", S.hull(mixed, ["CuZn"])["results"][0]["on_hull"])
print(f"\n{ok} checks passed")
