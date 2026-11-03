"""Run: python tests/test_matdata.py   (stdlib; needs crystal-structure-tools next door)"""
import csv, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import matdata as D
if D.C is None: print("SKIP: crystal-structure-tools is required"); sys.exit(0)
ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False
def w(path, rows):
    with open(path, "w", newline="") as f:
        x = csv.DictWriter(f, fieldnames=list(rows[0])); x.writeheader(); x.writerows(rows)

check("13 Matbench tasks are listed", len(D.datasets()) == 13)
check("steels and expt_gap sizes match the benchmark", D.MATBENCH["matbench_steels"][0] == 312 and D.MATBENCH["matbench_expt_gap"][0] == 4604)
check("tasks are either regression or classification", {d["kind"] for d in D.datasets()} == {"regression", "classification"})
check("fetch refuses an unknown dataset", raises(D.fetch, "matbench_nope", "x.csv"))

with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, "d.csv")
    w(p, [{"composition": "Fe2O3", "y": "2.0"}, {"composition": "Fe4O6", "y": "2.05"}, {"composition": "NaCl", "y": "8.5"}, {"composition": "NaBr", "y": "7.0"},
          {"composition": "KCl", "y": "8.4"}, {"composition": "GaAs", "y": "1.4"}, {"composition": "GaAs", "y": "0.2"}, {"composition": "Zz9", "y": "1"}, {"composition": "MgO", "y": "abc"}])
    s = D.summary(p, "composition", "y")
    check("summary: 9 rows, 7 usable, 2 unusable", s["rows"] == 9 and s["usable"] == 7 and s["unusable"] == 2)
    check("summary: Fe2O3 = Fe4O6 and the two GaAs rows give 2 duplicate rows", s["unique_formulas"] == 5 and s["duplicate_rows"] == 2)
    check("summary: chemical systems counted by element set", s["chemical_systems"] == 5)
    check("summary: target stats and mean-baseline MAE", s["target"]["max"] == 8.5 and s["target"]["min"] == 0.2 and abs(s["mean_baseline_mae"] - 3.21) < 0.01)
    check("summary: flags duplicates and the unparseable rows", any("repeat a formula" in f for f in s["flags"]) and any("could not be parsed" in f for f in s["flags"]))
    check("summary: a missing column raises", raises(D.summary, p, "nope"))
    a = D.audit(p, "composition", "y", 0.1)
    check("audit: GaAs labels 1.4 and 0.2 conflict; Fe2O3 duplicates agree", a["conflicting_formulas"] == 1 and a["worst"][0]["formula"].startswith("As") and a["duplicated_formulas"] == 2)
    check("audit: a loose tolerance clears the conflict", D.audit(p, "composition", "y", 2.0)["conflicting_formulas"] == 0)
    out = os.path.join(t, "o.csv")
    r = D.filt(p, "composition", out, has=["Cl"])
    check("filter --has Cl keeps NaCl and KCl", r["kept"] == 2)
    check("filter --only keeps compounds whose elements are all in the set", D.filt(p, "composition", out, only=["Ga", "As", "Na", "Br"])["kept"] == 3)
    check("filter --where on the target", D.filt(p, "composition", out, where="y>=8")["kept"] == 2)
    check("filter combining has and where", D.filt(p, "composition", out, has=["Na"], where="y<8")["kept"] == 1)
    check("filter with no match raises", raises(D.filt, p, "composition", out, has=["U"]))
    check("filter rejects a bad expression", raises(D.filt, p, "composition", out, where="y ~ 3"))
    # concentrated chemistry is flagged
    w(p, [{"composition": f, "y": str(i)} for i, f in enumerate(["LiFeO2", "Li2FeO3", "LiFe2O4", "LiFeO3", "NaCl"])])
    check("a dominant chemical system is flagged as a leak risk", any("chemical system" in f for f in D.summary(p, "composition", "y")["flags"]))
w(os.path.join(tempfile.gettempdir(), "_q.csv"), [{"composition": "Na2Cl2"}, {"composition": "GaAs"}])
with tempfile.TemporaryDirectory() as t2:
    p2 = os.path.join(t2, "d.csv"); w(p2, [{"composition": "NaCl", "y": "8.5"}, {"composition": "GaAs", "y": "1.4"}, {"composition": "KCl", "y": "8.4"}])
    r = D.filt(p2, "composition", os.path.join(t2, "o.csv"), not_in=(os.path.join(tempfile.gettempdir(), "_q.csv"), "composition"))
    check("filter --not-in removes rows whose reduced formula is in the other file (Na2Cl2 = NaCl)", r["kept"] == 1 and "KCl" in open(os.path.join(t2, "o.csv")).read())
    r = D.filt(p2, "composition", os.path.join(t2, "o2.csv"), keep_in=(os.path.join(tempfile.gettempdir(), "_q.csv"), "composition"))
    check("filter --keep-in keeps only rows whose reduced formula is in the other file", r["kept"] == 2)
print(f"\n{ok} checks passed")
