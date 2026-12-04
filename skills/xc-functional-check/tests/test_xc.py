"""Run: python tests/test_xc.py   (standard library). Known functional forms and a synthetic benchmark table."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import xc as X

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except (ValueError, SyntaxError): return True
    return False

pbe = X.constraints(*X.FORMS["pbe"])
check("PBE: Fx(0)=1, mu = 0.2195, max Fx approaches 1.804 (1.776 at s=10) and the local Lieb-Oxford bound holds", pbe["uniform_gas_limit"] and abs(pbe["mu_small_s"] - 0.2195) < 1e-3 and pbe["lieb_oxford_local_bound_1.804"] and 1.77 < pbe["max_Fx_on_grid"] <= 1.804)
check("PBEsol recovers the gradient-expansion coefficient 10/81", abs(X.constraints(*X.FORMS["pbesol"])["mu_small_s"] - 10 / 81) < 1e-3)
rev = X.constraints(*X.FORMS["revpbe"])
check("revPBE (kappa 1.245) violates the local bound at large s", not rev["lieb_oxford_local_bound_1.804"] and rev["first_violation_s"] is not None)
check("RPBE is monotone and bounded", X.constraints(*X.FORMS["rpbe"])["monotone_nondecreasing"] and X.constraints(*X.FORMS["rpbe"])["lieb_oxford_local_bound_1.804"])
bad = X.constraints("1.1 + 0.1*s**2", {})
check("a form with Fx(0)=1.1 fails the uniform-gas limit and the bound", not bad["uniform_gas_limit"] and not bad["lieb_oxford_local_bound_1.804"])
check("expressions with attribute access or unknown names are refused", raises(X.compile_expr, "__import__('os').system('x')", {}) and raises(X.compile_expr, "1 + q*s", {}))
rows = []
for i in range(10):
    rows.append({"dataset": "BH", "reaction": f"bh{i}", "reference": str(10.0 + i), "base": str(10.0 + i + 2.0), "new": str(10.0 + i + 1.0), "split": "train" if i < 7 else "test"})
for i in range(10):
    rows.append({"dataset": "NC", "reaction": f"nc{i}", "reference": str(1.0), "base": str(1.2), "new": str(1.3), "split": "train" if i < 7 else "test"})
e = X.errors(rows, "base", "split")
check("errors: per-dataset MAE (BH base 2.0, new 1.0; NC base 0.2, new 0.3)", e["datasets"]["BH"]["base"]["mae"] == 2.0 and e["datasets"]["BH"]["new"]["mae"] == 1.0 and abs(e["datasets"]["NC"]["new"]["mae"] - 0.3) < 1e-9)
check("errors: mean normalized ratio = (0.5 + 1.5)/2 = 1.0; new beats base on one dataset", abs(e["mean_normalized_error_ratio"]["new"] - 1.0) < 1e-9 and e["datasets_better_than_baseline"]["new"] == 1)
check("errors: WTMAD-2 weighting makes the small-energy NC set dominate", e["wtmad2_style"]["new"] > e["wtmad2_style"]["base"])
check("errors: --only test keeps 6 reactions", X.errors(rows, "base", "split", "test")["n_reactions"] == 6)
check("splits: clean table passes; a reaction in train and test is caught", X.splits(rows, "split")["clean"] and not X.splits(rows + [{**rows[0], "split": "test"}], "split")["clean"])
print(f"\n{ok} checks passed")
