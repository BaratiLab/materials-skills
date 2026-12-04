"""Run: python tests/test_thermal.py   (standard library). Synthetic signals with analytic answers."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import thermal as T

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

check("unit factor: 1 eV/(ps A K) = 1602.18 W/m K", abs(T.GK_TO_SI - 1602.18) < 0.01)
# Ornstein-Uhlenbeck flux: <J(0)J(t)> = s2 exp(-t/tau) -> integral s2*tau
rng = random.Random(1); dt, tau, s2, n = 0.01, 0.2, 4.0, 60000; phi = math.exp(-dt / tau); x = 0.0; J = []
for _ in range(n): x = phi * x + math.sqrt(s2 * (1 - phi ** 2)) * rng.gauss(0, 1); J.append(x)
V, Tk = 10000.0, 300.0; expect = s2 * tau * T.GK_TO_SI / (V * T.KB_EV * Tk ** 2)
g = T.green_kubo([J], dt, V, Tk, corr_ps=2.0, plateau=(1.0, 2.0))
check(f"green-kubo: OU flux recovers kappa {expect:.3f} W/mK within 15% (got {g['kappa_W_mK']})", abs(g["kappa_W_mK"] / expect - 1) < 0.15)
check("green-kubo: too short a series raises", raises(T.green_kubo, [J[:15]], dt, V, Tk, 2.0))
# NEMD: linear profile 0.5 K/A in the middle, flux 1e9 W/m2 -> kappa = 1e9 / 0.5e10 = 0.2 W/mK
xs = [float(i) for i in range(101)]; prof = [400 - 0.5 * u if 10 <= u <= 90 else (400 - 0.5 * 10 + 3 * (10 - u) if u < 10 else 400 - 0.5 * 90 - 3 * (u - 90)) for u in xs]
r = T.nemd(xs, prof, 1e9, (0.2, 0.8))
check("nemd: kappa = q/|dT/dx| = 0.2 W/mK on the middle region", abs(r["kappa_W_mK"] - 0.2) < 1e-6 and r["linear"])
check("flux: 1 eV/ps through 100 A2 = 1.602e11 W/m2; two-sided halves it", abs(T.flux(1.0, 100.0) / 1.602176634e11 - 1) < 1e-9 and abs(T.flux(1.0, 100.0, two_sided=True) / 0.801088317e11 - 1) < 1e-9)
# TBC: two slopes and a 20 K jump at x=50, flux 2e8 W/m2 -> G = 1e7 W/m2K = 10 MW/m2K
prof2 = [350 - 0.1 * u if u < 50 else 330 - 0.1 * u for u in xs]
b = T.tbc(xs, prof2, 50.0, (10, 45), (55, 90), 2e8)
check("tbc: 20 K jump under 2e8 W/m2 -> G = 10 MW/m2K", abs(b["delta_T_K"] - 20) < 1e-6 and abs(b["G_MW_m2K"] - 10) < 1e-6)
# size: 1/k = 1/100 + 50/L
L = [50, 100, 200, 400]; k = [1 / (0.01 + 50 / l / 100) for l in L]
check("size: extrapolates kappa_inf = 100", abs(T.size(L, k)["kappa_inf"] - 100) < 1e-6)
check("size: negative intercept raises", raises(T.size, [1, 2, 3], [1.0, 3.0, 9.0]))
print(f"\n{ok} checks passed")
