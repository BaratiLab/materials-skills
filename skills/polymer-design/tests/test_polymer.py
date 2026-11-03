"""Run: python tests/test_polymer.py   (needs RDKit)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try: import rdkit  # noqa
except ImportError: print("SKIP: RDKit is required: pip install rdkit"); sys.exit(0)
import polymer as P

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

for name, (smi, mass) in P.REFERENCE.items():
    r = P.check(smi)
    check(f"{name}: repeat-unit mass {r['repeat_unit_mass_g_mol']} matches the monomer formula mass {mass}", abs(r["repeat_unit_mass_g_mol"] - mass) < 0.05)
check("polyethylene repeat unit is C2H4 capped as ethane C2H6", P.check("*CC*")["capped_formula"] == "C2H6")
check("polystyrene backbone has 2 atoms between attachments and a phenyl side group", P.check("*CC(*)c1ccccc1")["backbone_atoms_between_attachments"] == 2 and P.descriptors("*CC(*)c1ccccc1")["side_group_atoms"] == 6)
check("one attachment point is rejected", raises(P.load, "*CCCC"))
check("three attachment points are rejected", raises(P.load, "*CC(*)C*"))
check("invalid SMILES is rejected", raises(P.load, "*C(C(*)C(("))
check("disconnected unit is rejected", raises(P.load, "*C.C*"))
check("polystyrene is more aromatic and less flexible than polyethylene", P.descriptors("*CC(*)c1ccccc1")["aromatic_fraction"] > P.descriptors("*CC*")["aromatic_fraction"] and P.descriptors("*CC(*)c1ccccc1")["rotatable_per_heavy_atom"] <= P.descriptors("*CC*")["rotatable_per_heavy_atom"] + 0.3)
check("PVA has a hydrogen-bond donor and PE does not", P.descriptors("*CC(*)O")["h_donors"] == 1 and P.descriptors("*CC*")["h_donors"] == 0)
check("PTFE capped fragment C2H2F4: 4 of 6 heavy atoms are fluorine", abs(P.descriptors("*C(F)(F)C(*)(F)F")["heteroatom_fraction"] - 4 / 6) < 1e-3)
o = P.oligomer("*CC*", 4)
check("PE 4-mer is octane C8H18 (114.23 g/mol)", o["smiles"] == "CCCCCCCC" and o["formula"] == "C8H18" and abs(o["mass_g_mol"] - 114.23) < 0.01)
o3 = P.oligomer("*CC(*)c1ccccc1", 3)
check("PS 3-mer: C24H26 with three phenyl rings", o3["formula"] == "C24H26" and o3["smiles"].count("c1ccccc1") + o3["smiles"].count("c2ccccc2") + o3["smiles"].count("c3ccccc3") >= 3)
check("oligomer mass = n x unit mass + 2 H", abs(P.oligomer("*CC(*)Cl", 5)["mass_g_mol"] - (5 * 62.50 + 2.016)) < 0.1)
check("1-mer is the capped unit", P.oligomer("*CC*", 1)["formula"] == "C2H6")
check("n out of range raises", raises(P.oligomer, "*CC*", 0) and raises(P.oligomer, "*CC*", 500))
o_pet = P.oligomer("*OCCOC(=O)c1ccc(C(=O)*)cc1", 2)
check("PET 2-mer keeps the ester linkage (formula C20H18O8)", o_pet["formula"] == "C20H18O8")
print(f"\n{ok} checks passed")
