"""Run: python tests/test_ions.py   (numpy). Analytic double-layer results and synthetic MD positions."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try: import numpy as np
except ImportError: print("SKIP: numpy is required"); sys.exit(0)
import ions as I

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

check("debye: 0.1 M 1:1 in water at 298 K -> 0.961 nm; 1 mM -> 9.6 nm", abs(I.debye(0.1)["debye_length_nm"] - 0.961) < 0.005 and abs(I.debye(0.001)["debye_length_nm"] - 9.61) < 0.05)
check("debye: Bjerrum length of water 0.71 nm; 2:2 halves the Debye length", abs(I.debye(0.1)["bjerrum_length_nm"] - 0.714) < 0.005 and abs(I.debye(0.1, 2)["debye_length_nm"] - 0.961 / 2) < 0.003)
w = I.pb(0.1, -0.02, 20.0)["summary"]
check(f"pb: a wide slit matches the Gouy-Chapman wall potential ({w['wall_potential_mV']} vs {w['gouy_chapman_single_wall_mV']} mV)", abs(w["wall_potential_mV"] - w["gouy_chapman_single_wall_mV"]) < 0.5 and abs(w["midplane_potential_mV"]) < 0.1)
check("pb: counter-ion surplus balances the wall charge (electroneutrality within 1%)", abs(w["electroneutrality_residual"]) < 0.01)
nar = I.pb(0.1, -0.02, 2.0); s = nar["summary"]
check("pb: in a 2 nm slit double layers overlap and the midplane potential is far from zero", s["overlapping_double_layers"] and abs(s["midplane_potential_mV"]) > 5)
check("pb: counter-ions (cations at a negative wall) are enriched at the wall", nar["c_counter_M"][0] > 0.1 > nar["c_anion_M"][0])
lo = I.pb(0.1, -0.001, 20.0)["summary"]; lam = 0.961e-9; dh = -0.001 * lam / (78.4 * I.EPS0) * 1000
check("pb: low charge reproduces the Debye-Hueckel potential sigma*lambda/eps", abs(lo["wall_potential_mV"] / dh - 1) < 0.02)
rng = np.random.default_rng(0); W = 30.0
z = np.concatenate([rng.uniform(3, 27, 40000), rng.normal(4.0, 0.3, 8000).clip(3, 27), rng.normal(26.0, 0.3, 8000).clip(3, 27)])
mid, c, p, o = I.profile(z, W, 900.0, 1000, 0.2)
check("profile: probability sums to 1 and mean ion count per frame is kept", abs(p.sum() - 1) < 1e-9 and abs(o["ions_per_frame"] - 56.0) < 1e-9)
check("profile: first peak 4 A from the wall, depletion zone of ~3 A", abs(o["first_peak_from_wall_A"] - 4.0) < 0.3 and 2.5 < o["depleted_within_A"] < 3.5)
check("profile: concentration integrates to ions per frame", abs(float((c * 900 * 0.2 * 1e-27 * I.NA).sum()) - 56.0) < 1e-6)
check("profile: positions outside the channel raise", raises(I.profile, [-1.0, 2.0], W, 900, 10))
cmp_same = I.compare(p, p); cmp_diff = I.compare(p, np.ones_like(p))
check("compare: identical profiles have zero divergence; a flat prediction does not", cmp_same["js_divergence"] < 1e-9 and cmp_diff["js_divergence"] > 0.01)
print(f"\n{ok} checks passed")
