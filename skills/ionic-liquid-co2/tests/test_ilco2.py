"""Run: python tests/test_ilco2.py   (RDKit; numpy for the baseline). Synthetic measurements with a known dependence."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try: import rdkit  # noqa
except ImportError: print("SKIP: RDKit is required: pip install rdkit"); sys.exit(0)
import ilco2 as I

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

bmim_bf4 = "CCCCn1cc[n+](C)c1.F[B-](F)(F)F"
p = I.parse(bmim_bf4)
check("parse: [BMIM][BF4] is neutral, 226.0 g/mol, cation and anion assigned", p["neutral"] and abs(p["molar_mass_g_mol"] - 226.03) < 0.05 and "B-" in p["anion"] and "n+" in p["cation"])
check("parse: a lone cation or invalid SMILES raises", raises(I.parse, "CCCCn1cc[n+](C)c1") and raises(I.parse, "C1CC"))
check("parse: [BMIM]2[SO4] style 2:1 salt is neutral", I.parse("CCCCn1cc[n+](C)c1.CCCCn1cc[n+](C)c1.O=S(=O)([O-])[O-]")["neutral"])
u = I.units(x=0.5, il=bmim_bf4)
check("units: x = 0.5 in [BMIM][BF4] -> 4.424 mol/kg, and back", abs(u["molality_mol_kg"] - 1 / 0.22603) < 0.01 and abs(I.units(m=u["molality_mol_kg"], mass=u["il_molar_mass"])["x_co2"] - 0.5) < 1e-5)
cats = ["CCCCn1cc[n+](C)c1", "CCn1cc[n+](C)c1", "CCCCCCn1cc[n+](C)c1", "CCCC[N+](CCCC)(CCCC)CCCC", "CCCC[P+](CCCC)(CCCC)CCCC", "CCCC[n+]1ccccc1"]
ans = ["F[B-](F)(F)F", "F[P-](F)(F)(F)(F)F", "O=S(=O)([N-]S(=O)(=O)C(F)(F)F)C(F)(F)F", "CC(=O)[O-]", "[Cl-]"]
rng = random.Random(0); rows = []
for c in cats:
    for a in ans:
        s = c + "." + a; base = 0.1 + (0.25 if "C(F)(F)F" in a else 0) + (0.3 if "CC(=O)[O-]" in a else 0) + 0.02 * c.count("C") / 4
        for T in (298, 323):
            for P in (5, 20):
                rows.append({"smiles": s, "T": str(T), "P": str(P), "x_co2": str(round(base * (P / 20) ** 0.5 * math.exp(-(T - 298) / 60) + rng.gauss(0, 0.005), 4))})
out, rep = I.split(rows, "smiles", "il", 5)
check("split by IL: all four measurements of an IL share a fold, so no IL leaks", rep["test_rows_sharing_il_with_train"] == 0)
check("split by IL still shares ions with training (reported, not hidden)", rep["test_rows_sharing_cation_with_train"] > 0 and rep["test_rows_sharing_anion_with_train"] > 0)
_, rep2 = I.split(rows, "smiles", "anion", 5)
check("split by anion: no test anion appears in training", rep2["test_rows_sharing_anion_with_train"] == 0)
f = I.fragments(rows, "smiles", "x_co2")
top = [g["group"] for g in f["groups"][:3]]
check("fragments: acetate (carboxylate) and CF3 groups rank among the largest effects", any("acet" in t or "carbox" in t for t in top) and any("CF3" in t or "triflyl" in t for t in [g["group"] for g in f["groups"][:5]]))
try:
    import numpy  # noqa
    b = I.baseline(rows, "smiles", "x_co2", ["T", "P"], "il", 5)
    check("baseline grouped by IL: a fingerprint model beats the mean", b["beats_mean"])
except ImportError:
    print("SKIP baseline (numpy)")
print(f"\n{ok} checks passed")
