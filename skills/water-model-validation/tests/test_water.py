"""Run: python tests/test_water.py   (standard library). Synthetic data with analytic answers."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import water as W

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

V0 = 512 * W.M_H2O / W.NA / 0.99705 * 1e24; rng = random.Random(0)
check(f"density: 512 molecules in {V0:.0f} A3 -> 0.99705 g/cm3", abs(W.density([V0] * 20, 512)["density_g_cm3"] - 0.99705) < 1e-5)
var = 4.525e-5 / 1e5 * W.KB * 298.15 * V0 / 1e-30; V = [V0 + math.sqrt(var) * rng.gauss(0, 1) for _ in range(40000)]
check("compress: fluctuations give 4.5e-5 /bar within 3%", abs(W.compress(V, 298.15)["compressibility_per_bar"] / 4.525e-5 - 1) < 0.03)
P = [1, 250, 500, 750, 1000]; Vp = [V0 * math.exp(-4.525e-5 * (p - 1)) for p in P]
check("compress-pv: exponential V(P) gives 4.5e-5 /bar within 2%", abs(W.compress_pv(Vp, P)["compressibility_per_bar"] / 4.525e-5 - 1) < 0.02)
T = [278, 288, 298.15, 308, 318]; Vt = [V0 * (1 + 2.572e-4 * (t - 298.15) + 4e-6 * (t - 298.15) ** 2) for t in T]
check("expansion: quadratic V(T) gives alpha = 2.572e-4 at 298.15 K", abs(W.expansion(Vt, T)["expansion_per_K"] / 2.572e-4 - 1) < 1e-6)
t = [i * 1.0 for i in range(101)]; D = 2.0; msd = [6 * D * 1e-9 * 1e20 / 1e12 * x for x in t]   # 6 D t in A2 with t in ps (1e-9 m2/s = 0.1 A2/ps)
d = W.diffusion(t, msd, 25.0)
check("diffusion: slope gives D_pbc = 2.0e-9 m2/s; Yeh-Hummer adds ~0.25e-9 for a 25 A box", abs(d["D_pbc_1e-9_m2_s"] - 2.0) < 1e-6 and 0.2 < d["yeh_hummer_correction"] < 0.3)
check("hvap: E_gas - E_liq + RT = 41.5 + 2.479 kJ/mol", abs(W.hvap(-41.5, 0.0)["hvap_kJ_mol"] - 43.979) < 1e-3)
c = W.compare({"density_g_cm3": 0.9954, "compressibility_per_bar": 4.435e-5, "expansion_per_K": 1.366e-4})
check("compare: c34-like values pass density and compressibility, fail expansion (-47%)", [x["pass"] for x in c["comparisons"]] == [True, True, False] and c["worst"] == "expansion_per_K")
check("compare: no known property raises", raises(W.compare, {"foo": 1}))
print(f"\n{ok} checks passed")
