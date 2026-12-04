"""Run: python tests/test_polymd.py   (standard library). Fixtures are synthetic with known answers."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import polymd as P

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

b = P.box(104.15, 40, 10, 1.05)
check("box: 10 PS 40-mers at 1.05 g/cm3 -> 41660 g/mol in 65885 A^3, edge 40.4 A", abs(b["total_mass_g_mol"] - 41660) < 1 and abs(b["volume_A3"] - 41660 / 6.02214076e23 / 1.05 * 1e24) < 1 and abs(b["edge_A"] - 40.38) < 0.05)
check("box: lower build density gives a larger edge", P.box(104.15, 40, 10, 1.05, 0.3)["build_edge_A"] > b["edge_A"])
check("box: non-positive input raises", raises(P.box, 0, 40, 10, 1.0))
rng = random.Random(0)
flat = [1.0 + rng.gauss(0, 0.001) for _ in range(400)]; drifting = [0.8 + 0.0005 * i + rng.gauss(0, 0.001) for i in range(400)]
check("converge: a flat density series passes the gate", P.converge(flat)["converged"])
c = P.converge(drifting); check("converge: a series still densifying fails on drift", not c["converged"] and "drift" in c["fails"])
check("converge: too few points raises", raises(P.converge, [1.0] * 5))
T = list(range(200, 501, 20)); tg0 = 373.0
y = [1.10 - 2.0e-4 * (t - 200) - 4.0e-4 * max(0, t - tg0) + rng.gauss(0, 0.0005) for t in T]
r = P.tg_fit(T, y, boot=100)
check(f"tg: hinge fit recovers Tg 373 K within 8 K (got {r['tg_K']})", abs(r["tg_K"] - tg0) < 8 and r["tg_95ci_K"][0] <= r["tg_K"] <= r["tg_95ci_K"][1])
check("tg: rubbery slope about 3x the glassy slope", 2.4 < r["slope_ratio_rubbery_over_glassy"] < 3.6 and r["hinge_improves_fit"])
check("tg: a straight line shows no transition", not P.tg_fit(T, [1.1 - 3e-4 * t for t in T], boot=20)["hinge_improves_fit"])
# fluctuation modulus: K = kT<V>/var(V); choose var to give 4 GPa
V0, Tk, K = 60000.0, 300.0, 4.0e9; var = P.KB * Tk * V0 / K / 1e-30; sd = math.sqrt(var)
vs = [V0 + sd * g for g in (rng.gauss(0, 1) for _ in range(20000))]
check("modulus: volume fluctuations give 4 GPa within 5%", abs(P.modulus(vs, Tk)["bulk_modulus_GPa"] - 4.0) < 0.2)
Vs = [60000 * (1 - 0.002 * i) for i in range(6)]; Ps = [(-4.0e9 * math.log(v / 60000)) / 101325 for v in Vs]
check("modulus: P-V scan gives ~4 GPa", abs(P.modulus(Vs, P=Ps)["bulk_modulus_GPa"] - 4.0) < 0.1)
g = P.grade("aPS", density=1.02, tg=420)
check("grade: aPS density 1.02 passes (3%), Tg 420 K fails (+47 K)", [c["pass"] for c in g["comparisons"]] == [True, False] and g["passed"] == 1)
check("grade: modulus needs an explicit reference; unknown polymer raises", raises(P.grade, "aPS", modulus_gpa=3.0) and raises(P.grade, "PMMA", density=1.1))
print(f"\n{ok} checks passed")
