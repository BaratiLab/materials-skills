"""Run: python tests/test_select.py   (standard library only). Small tables whose answers can be read off by hand."""
import csv, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import select_batch as S

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False
def table(header, rows):
    p = os.path.join(tempfile.mkdtemp(), "c.csv")
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    return p

# gap (max) vs hull distance (min)
p = table(["id", "gap", "ehull"], [("a", 3.0, 0.00), ("b", 4.0, 0.10), ("c", 2.0, 0.20), ("d", 3.5, 0.05), ("e", 1.0, "")])
o = S.pareto(p, ["gap"], ["ehull"])
check("a, b and d are not beaten on both objectives", sorted(o["front_1"]) == ["a", "b", "d"])
check("c is dominated by a, so it sits on front 2", o["fronts"] == 2)
check("a row with a missing objective is reported, not ranked", o["missing"] == ["e"] and o["n_ranked"] == 4)
check("one objective degenerates to a sort: the best is alone on front 1", S.pareto(p, ["gap"], [])["front_1"] == ["b"])
check("pareto needs an objective", raises(S.pareto, p, [], []))
check("an unknown column is refused", raises(S.pareto, p, ["nope"], []))

q = table(["id", "mu", "sd", "x", "y"], [("a", 1.0, 0.0, 0.0, 0.0), ("b", 0.9, 0.0, 0.01, 0.0), ("c", 0.8, 0.5, 1.0, 1.0), ("d", 0.1, 0.0, 0.5, 0.5)])
b = S.pick(q, 2, ["mu"], [], sigma="sd", kappa=0.0)
check("kappa 0 exploits: the two best means are a then b", [x["id"] for x in b["batch"]] == ["a", "b"])
b = S.pick(q, 2, ["mu"], [], sigma="sd", kappa=1.0)
check("kappa 1 lets the uncertain c (0.8 + 0.5) lead", b["batch"][0]["id"] == "c")
b = S.pick(q, 2, ["mu"], [], kappa=0.0, features=["x", "y"], min_dist=0.1)
check("the diversity filter skips b, a near-copy of a, and takes c", [x["id"] for x in b["batch"]] == ["a", "c"] and b["skipped_for_diversity"][0] == {"id": "b", "too_close_to": "a"})
b = S.pick(q, 1, [], ["mu"], kappa=0.0)
check("minimising picks the smallest value", b["batch"][0]["id"] == "d")
check("asking for more than exist returns what exists", S.pick(q, 10, ["mu"], [])["k_chosen"] == 4)
check("pick refuses two objectives", raises(S.pick, q, 2, ["mu"], ["sd"]))
check("min-dist without features is refused", raises(S.pick, q, 2, ["mu"], [], min_dist=0.2))
out = os.path.join(tempfile.mkdtemp(), "b.csv"); S.pick(q, 2, ["mu"], [], out=out)
check("the batch file carries batch_rank 1..k", [r["batch_rank"] for r in csv.DictReader(open(out))] == ["1", "2"])
w = table(["id", "status", "mu"], [("a", "dropped", 9.0), ("b", "active", 1.0), ("c", "active", 2.0)])
check("--where status=active leaves dropped rows out of the pick", S.pick(w, 1, ["mu"], [], where="status=active")["batch"][0]["id"] == "c")
check("--where filters the pareto ranking too", S.pareto(w, ["mu"], [], where="status=active")["front_1"] == ["c"])
check("a malformed --where is refused", raises(S.pick, w, 1, ["mu"], [], where="status"))
print(f"\n{ok} checks passed")
