"""Run: python tests/test_matml.py   (needs numpy; scikit-learn optional for rf)"""
import csv, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try: import numpy as np
except ImportError: print("SKIP: numpy is required (pip install numpy)"); sys.exit(0)
import matml as M

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

check("parse Fe2O3", M.parse_formula("Fe2O3") == {"Fe": 2.0, "O": 3.0})
check("parse decimals and groups", abs(M.parse_formula("Mg(OH)0.5")["O"] - 0.5) < 1e-12)
check("unknown element raises", raises(M.parse_formula, "Qq2"))
check("empty string raises", raises(M.parse_formula, ""))
check("feature vector length matches names", len(M.features(M.parse_formula("NaCl"))) == len(M.feature_names()) == 5 * 10 + 6 + 94)
f = dict(zip(M.feature_names(), M.features(M.parse_formula("NaCl"))))
check("NaCl mean electronegativity = (0.93+3.16)/2", abs(f["X_mean"] - (0.93 + 3.16) / 2) < 1e-6)
check("NaCl electronegativity range 2.23", abs(f["X_range"] - 2.23) < 1e-6)
check("NaCl atomic fractions 0.5/0.5", f["frac_Na"] == 0.5 and f["frac_Cl"] == 0.5)
check("NaCl ionic character high (>0.7)", f["max_ionic_character"] > 0.7)
check("single element has zero range", dict(zip(M.feature_names(), M.features({"Cu": 1.0}))) ["X_range"] == 0.0)
check("fractions are scale invariant", np.allclose(M.features({"Fe": 2.0, "O": 3.0}), M.features({"Fe": 4.0, "O": 6.0}), equal_nan=True))
check("chemical system is sorted elements", M.chemsys("Fe2O3") == "Fe-O" and M.chemsys("O3Fe2") == "Fe-O")
check("reduced key equates Fe4O6 and Fe2O3", M.reduced_key("Fe4O6") == M.reduced_key("Fe2O3"))

# synthetic benchmark: property is a smooth function of composition, so models can learn it
rng = np.random.default_rng(0); els = ["Fe", "Ni", "Cr", "Al", "Ti", "Cu", "Zn", "Mg", "Si", "Mn"]
rows = []
for i in range(240):
    a, b = rng.choice(len(els), 2, replace=False); x = round(float(rng.uniform(0.1, 0.9)), 2)
    comp = {els[a]: x, els[b]: 1 - x}; f_ = dict(zip(M.feature_names(), M.features(comp)))
    rows.append({"composition": f"{els[a]}{x}{els[b]}{round(1 - x, 2)}", "y": str(round(3 * f_["X_mean"] + 0.1 * f_["mass_mean"], 4))})
d = tempfile.mkdtemp(); path = os.path.join(d, "data.csv"); M.write_rows(path, rows)
X, y, keep, bad = M.cols_for(rows, "composition", "y")
check("all rows readable", len(y) == 240 and bad == 0)
tr, te = slice(0, 180), slice(180, 240)
for kind in ("ridge", "knn"):
    p, _ = M.Model(kind).fit(X[tr], y[tr]).predict(X[te]); mm = M.metrics(y[te], p)
    check(f"{kind} beats the mean baseline on a learnable target", mm["mae"] < M.metrics(y[te], M.Model("mean").fit(X[tr], y[tr]).predict(X[te])[0])["mae"])
p, _ = M.Model("ridge").fit(X[tr], y[tr]).predict(X[te])
check("ridge recovers a linear target (R2 > 0.95)", M.metrics(y[te], p)["r2"] > 0.95)
check("mean model predicts the training mean", abs(M.Model("mean").fit(X[tr], y[tr]).predict(X[te])[0][0] - float(np.mean(y[tr]))) < 1e-9)
check("unknown model raises", raises(M.Model("svm").fit, X[tr], y[tr]))
check("metrics: perfect prediction", M.metrics([1, 2, 3], [1, 2, 3])["mae"] == 0 and M.metrics([1, 2, 3], [1, 2, 3])["r2"] == 1)
check("metrics: constant prediction has no spearman", M.metrics([1, 2, 3], [2, 2, 2])["spearman"] is None)
check("ranks average ties", list(M.rank([1, 2, 2, 3])) == [1, 2.5, 2.5, 4])

# splitting: no chemical system on both sides
tri, vai, tei = M.split_rows(rows, "composition", "chemsys", (0.8, 0.1, 0.1), 0)
trr, ter = [rows[i] for i in tri], [rows[i] for i in tei]
lk = M.leakage(trr, ter, "composition")
check("chemsys split: zero shared chemical systems", lk["shared_chemical_systems"] == 0 and lk["shared_formulas"] == 0)
check("split covers every row exactly once", sorted(tri + vai + tei) == list(range(240)))
rnd = M.split_rows(rows, "composition", "none", (0.8, 0.1, 0.1), 0)
check("random split leaks chemical systems here (only 45 systems)", M.leakage([rows[i] for i in rnd[0]], [rows[i] for i in rnd[2]], "composition")["shared_chemical_systems"] > 0)
check("same seed gives same split", M.split_rows(rows, "composition", "chemsys", (0.8, 0.1, 0.1), 0) == [tri, vai, tei])
rep = M.report(trr, ter, "composition", "y", "ridge", 0)
check("report carries baselines and a verdict", {"mean", "knn", "ridge"} <= set(rep["metrics"]) and "verdict" in rep)
cvr = M.cv(rows, "composition", "y", "ridge", 4, "chemsys", 0)
check("grouped CV reports mean, knn and model", set(cvr["cv_mae"]) == {"mean", "knn", "ridge"} and cvr["cv_mae"]["ridge"]["folds"] == 4)
try:
    from sklearn.ensemble import RandomForestRegressor  # noqa
    p, sd = M.Model("rf").fit(X[tr], y[tr]).predict(X[te])
    check("rf gives predictions with spread", len(p) == 60 and (sd >= 0).all() and M.metrics(y[te], p)["r2"] > 0.5)
except ImportError: print("SKIP rf check (scikit-learn not installed)")
check("unreadable composition rows are skipped", M.matrix([{"composition": "Fe2O3"}, {"composition": "??"}], "composition")[1] == 1)
check("all-unreadable column raises", raises(M.matrix, [{"composition": "??"}], "composition"))
import subprocess, tempfile as _tf
HERE = os.path.dirname(os.path.abspath(__file__))
_d = _tf.mkdtemp(); _t = os.path.join(_d, "t.csv"); open(_t, "w").write("composition,y\nNaCl,1\nKCl,2\nMgO,3\nCaO,4\nSiO2,5\nGaAs,6\n")
_r = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "matml.py"), "predict", _t, _t, "--target", "y", "--model", "rf", "--exclude-self", "--out", os.path.join(_d, "o.csv")], capture_output=True, text=True)
check("predict --exclude-self is refused for rf, where it cannot work", _r.returncode != 0 and "knn" in _r.stderr)
_r = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "matml.py"), "predict", _t, _t, "--target", "y", "--model", "knn", "--exclude-self", "--out", os.path.join(_d, "o.csv")], capture_output=True, text=True)
check("predict --exclude-self works for knn and flags rows seen in training", _r.returncode == 0 and '"in_train": 6' in _r.stdout)
print(f"\n{ok} checks passed")
