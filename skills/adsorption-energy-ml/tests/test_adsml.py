"""Run: python tests/test_adsml.py   (text, split: standard library; features and models need numpy; structure text needs ase)
Fixtures are synthetic: a known linear energy model over site electronegativity and adsorbate, so the right answers are known."""
import csv, os, random, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import adsml as A

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

t = A.text_string("*CO", "Pt3Ni", "111", "C:Pt,Ni;O:")
check("text: three sections separated by </s>", t == "*CO</s>Pt3Ni (1 1 1)</s>C [Ni Pt] O []")
check("text: Miller index as '1 1 1', '(1,1,1)', '211' and '1-10'", A.miller("1 1 1") == A.miller("(1,1,1)") == [1, 1, 1] and A.miller("211") == [2, 1, 1] and A.miller("1-10") == [1, -1, 0])
check("formula: *CH2OH has 1 C, 3 H, 1 O", A.formula("*CH2OH") == {"C": 1, "H": 3, "O": 1})
check("bad element, bad Miller index and two-index facet raise", raises(A.formula, "Xx2") and raises(A.miller, "1a1") and raises(A.miller, "11"))

metals = ["Pt", "Pd", "Ni", "Cu", "Ag", "Au", "Rh", "Ir", "Co", "Ru", "Zn", "Fe"]
bulks = [f"{a}3{b}" for a in metals for b in metals if a != b][:60]
ads = {"*CO": -0.8, "*OH": 0.2, "*H": -0.3, "*O": -1.0, "*N": -0.6, "*CH3": -0.1, "*NH2": -0.4}
rng = random.Random(1); rows = []
for b in bulks:
    comp = list(A.formula(b))
    for ad, e0 in ads.items():
        site = [rng.choice(comp) for _ in range(rng.choice([1, 2, 3]))]
        x = sum(A.EL[s]["X"] for s in site) / len(site)
        e = e0 + 1.5 * (x - 2.0) - 0.15 * len(site) + rng.gauss(0, 0.05)
        rows.append({"adsorbate": ad, "bulk": b, "miller": "111", "site": " ".join(site), "energy": round(e, 4), "system": f"{ad}|{b}"})
out, rep = A.split(rows, "both", 0.2, 0)
check("split: all four test splits are populated", all(rep["splits"][k]["n"] > 0 for k in ("id", "ood_ads", "ood_cat", "ood_both")))
check("split: no held-out adsorbate or bulk leaks into train", rep["leakage_rows"] == 0)
check("split: in-distribution test shares adsorbates and bulks with train", rep["splits"]["id"]["adsorbates_seen_in_train"] == rep["splits"]["id"]["n"])
check("split: unknown mode raises", raises(A.split, rows, "facet"))

try:
    import numpy as np
except ImportError:
    print(f"SKIP numpy checks\n\n{ok} checks passed"); sys.exit(0)
f = A.features(rows[0])
check("features: site, bulk, facet and adsorbate groups are present", all(any(k.startswith(p) for k in f) for p in ("site_", "bulk_", "miller_", "ads_")))
check("features: Pt3Ni bulk mean electronegativity is (3 x 2.28 + 1.91) / 4", abs(A.features({"adsorbate": "*CO", "bulk": "Pt3Ni", "site": "Pt", "miller": "111"})["bulk_mean_X"] - (3 * 2.28 + 1.91) / 4) < 0.01)
r = A.cv(rows, "energy", "bulk", 5)
check("cv grouped by bulk: ridge MAE is under 60% of the mean baseline", r["cv"]["ridge"]["mae"] < 0.6 * r["cv"]["mean"]["mae"] and r["beats_mean"])
check("cv: EwT and within-0.1 fractions are reported", 0 <= r["cv"]["ridge"]["ewt_0.02"] <= r["cv"]["ridge"]["within_0.1"] <= 1)
check("cv: too few groups for the folds raises", raises(A.cv, rows[:7], "energy", "bulk", 5))
im = A.importance(rows, "energy", "bulk", 3, repeats=2)
top = [x["feature"] for x in im["importance_mae_increase"][:4]]
check("importance: a site-electronegativity or adsorbate feature ranks first", top[0].startswith(("site_", "ads_")))
d = tempfile.mkdtemp(); p = os.path.join(d, "pred.csv")
pr = [{**x, "pred": x["energy"] + (0.3 if x["bulk"] < "N" else -0.2) + random.Random(i).gauss(0, 0.02)} for i, x in enumerate(rows)]
for x in pr: x["sys2"] = x["bulk"]
dl = A.delta(pr, "energy", "pred", "sys2")
check("delta: a per-bulk systematic offset cancels in energy differences", dl["mae_energy_difference"] < 0.2 * dl["mae_energy"] and dl["error_cancellation"])
check("delta: ordering within a bulk is almost always right", dl["ordering_accuracy"] > 0.95)
check("delta: a key with single rows raises", raises(A.delta, pr, "energy", "pred", "system"))

try:
    import warnings; warnings.filterwarnings("ignore")
    from ase.build import fcc111, add_adsorbate, molecule
    from ase.io import write
    slab = fcc111("Pt", (2, 2, 3), vacuum=8.0); add_adsorbate(slab, molecule("CO"), 1.85, "ontop", mol_index=1); cp = os.path.join(d, "co.cif"); write(cp, slab)
    o = A.text_from_structure(cp, 2, "Pt", "1 1 1")
    check("text from structure: CO atop Pt(111) -> carbon bonded to one Pt, oxygen to none", o["text"] == "*CO</s>Pt (1 1 1)</s>C [Pt] O []")
except ImportError:
    print("SKIP ase check")
print(f"\n{ok} checks passed")
