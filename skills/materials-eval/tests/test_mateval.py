"""Run: python tests/test_mateval.py   (needs numpy; crystal-structure-tools for formula and CIF checks)"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
try: import numpy as np
except ImportError: print("SKIP: numpy is required (pip install numpy)"); sys.exit(0)
import mateval as E
if E.C is None: print("SKIP: crystal-structure-tools is required for the generator checks"); sys.exit(0)
ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

rng = np.random.default_rng(1); y = rng.normal(2, 1, 200); good = y + rng.normal(0, 0.2, 200); bad = y + rng.normal(0, 0.8, 200)
rows = [{"y": str(a), "good": str(b), "bad": str(c), "g": "A" if i % 2 else "B"} for i, (a, b, c) in enumerate(zip(y, good, bad))]
m = E.metrics(rows, "y", "good", group="g", train_mean=2.0)
check("metrics: model MAE about 0.16 (0.2 x 0.8) and beats the mean baseline", 0.12 < m["model"]["mae"] < 0.2 and m["skill_vs_baseline"] > 0.7)
check("metrics: mean baseline MAE about 0.8 for N(2,1)", 0.6 < m["mean_baseline"]["mae"] < 1.0)
check("metrics: groups are reported separately", set(m["by_group"]) == {"A", "B"} and m["by_group"]["A"]["n"] == 100)
check("metrics: a perfect model has R2 1 and MAE 0", E.metrics(rows, "y", "y")["model"]["mae"] == 0 and E.metrics(rows, "y", "y")["model"]["r2"] == 1)
check("metrics: the optimistic baseline is labelled when no training mean is given", "optimistic" in E.metrics(rows, "y", "good")["baseline_source"])
check("metrics: a constant prediction has no Spearman", E.basic(np.array([1., 2, 3]), np.array([2., 2, 2]))["spearman"] is None)
check("metrics: missing column raises", raises(E.metrics, rows, "y", "nope"))
check("metrics: fewer than three rows raises", raises(E.metrics, rows[:2], "y", "good"))
c = E.compare(rows, "y", "good", "bad")
check("compare: the clearly better model wins with a CI below zero", c["ci95"][1] < 0 and "good is better" in c["verdict"])
check("compare: reversed arguments reverse the verdict", "good is better" in E.compare(rows, "y", "bad", "good")["verdict"] and E.compare(rows, "y", "bad", "good")["ci95"][0] > 0)
same = E.compare(rows, "y", "good", "good")
check("compare: identical models show no significant difference", "no significant" in same["verdict"] and same["mae_a_minus_b"] == 0)
check("compare: same seed, same interval", E.compare(rows, "y", "good", "bad", seed=3)["ci95"] == E.compare(rows, "y", "good", "bad", seed=3)["ci95"])

train = [{"composition": f} for f in ["NaCl", "MgO", "Fe2O3", "SiO2", "GaAs"]]
gen = [{"composition": f} for f in ["NaCl", "Na2Cl2", "KBr", "Fe2O3", "CaTiO3", "NaCl2", "Xx2O", "CaTiO3", "LiF"]]
g = E.generator(gen, "composition", train, "composition")
check("generator: 8 of 9 strings parse (one invalid element)", abs(g["parseable"] - 8 / 9) < 1e-3)
check("generator: NaCl2 is charge-implausible, so validity is 7/9", abs(g["valid"] - 7 / 9) < 1e-3)
check("generator: uniqueness is over valid rows: 5 distinct of 7 (NaCl = Na2Cl2, CaTiO3 repeated)", abs(g["unique"] - 5 / 7) < 1e-3)
check("generator: NaCl, Na2Cl2 and Fe2O3 are known; KBr, CaTiO3 and LiF novel", g["n_unique_novel"] == 3 and abs(g["novel_of_unique"] - 3 / 5) < 1e-3)
check("generator: element entropy and diversity are reported", g["n_elements_used"] >= 8 and g["mean_pairwise_distance"] > 0 and g["element_entropy_bits"] > 2)
check("generator: empty input raises", raises(E.generator, [], "composition", train, "composition"))
d = tempfile.mkdtemp()
L, s = E.C.build_proto("rocksalt", ["Na", "Cl"], 5.64); E.C.write_cif(os.path.join(d, "a.cif"), "a", L, s)
L, s = E.C.build_proto("rocksalt", ["Na", "Cl"], 5.64); E.C.write_cif(os.path.join(d, "b.cif"), "b", L, s)
L, s = E.C.build_proto("rocksalt", ["Na", "Cl"], 1.5); E.C.write_cif(os.path.join(d, "c.cif"), "c", L, s)
L, s = E.C.build_proto("fcc", ["Cu"], 3.6); E.C.write_cif(os.path.join(d, "e.cif"), "e", L, s)
open(os.path.join(d, "bad.cif"), "w").write("not a cif")
cf = E.cifs(d)
check("cifs: 5 files, 4 readable", cf["n_files"] == 5 and cf["readable"] == 4)
check("cifs: the compressed cell is invalid, so 3 of 5 are valid", abs(cf["valid"] - 3 / 5) < 1e-3)
check("cifs: duplicates (a and b) collapse in uniqueness", cf["unique_formula_volume"] < 1.0)
check("cifs: failure reasons are counted", cf["failure_reasons"])
check("cifs: empty directory raises", raises(E.cifs, tempfile.mkdtemp()))
print(f"\n{ok} checks passed")
