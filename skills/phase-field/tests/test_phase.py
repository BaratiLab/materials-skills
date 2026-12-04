"""Run: python tests/test_phase.py   (numpy; a 64x64 Cahn-Hilliard run takes a few seconds)."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try: import numpy as np
except ImportError: print("SKIP: numpy is required"); sys.exit(0)
import phase as P

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1

check("spinodal: c0 = 0 is unstable, c0 = 0.7 is metastable (1/sqrt3 = 0.577)", P.spinodal(0.0)["inside_spinodal"] and not P.spinodal(0.7)["inside_spinodal"] and "nucleation" in P.spinodal(0.7)["regime"])
d = tempfile.mkdtemp(); f, t = P.simulate(64, 0.0, 3000, 0.05, snap=100, seed=1); p = os.path.join(d, "r.npz"); np.savez_compressed(p, frames=f, times=t)
a = P.analyze(p)
check("simulate: symmetric quench separates into +-1 phases", a["separated"])
check("simulate: mass is conserved to 1e-8", a["mass_conserved"])
check("simulate: area fraction near 0.5 for c0 = 0", 0.35 < a["area_fraction_plus"] < 0.65)
check("free energy decreases from the quench to the end", P.stats(f[0])["free_energy"] > a["free_energy"])
L0, L1 = P.stats(f[5])["length_scale"], P.stats(f[-1])["length_scale"]
check("domains coarsen: length scale grows", L1 > L0)
f2, t2 = P.simulate(64, -0.3, 3000, 0.05, snap=100, seed=1); p2 = os.path.join(d, "r2.npz"); np.savez_compressed(p2, frames=f2, times=t2)
check("off-critical c0 = -0.3: minority phase fraction ~0.35", 0.25 < P.analyze(p2)["area_fraction_plus"] < 0.45)
c = P.coarsen(p, 0.3)
check(f"coarsening exponent between 0.15 and 0.5 (got {c['alpha']}; 1/3 expected at late times in large boxes)", 0.15 < c["alpha"] < 0.5)
cm = P.compare(p, p)
check("compare: a field against itself has zero error and full pixel agreement", cm["pixel_agreement"] == 1.0 and cm["free_energy_rel_error"] == 0)
check("compare: two seeds differ pixelwise but agree statistically (area within 15%)", (lambda r: r["pixel_agreement"] < 0.9 and r["area_fraction_rel_error"] < 0.15)(P.compare(p, (np.savez_compressed(os.path.join(d, "s.npz"), frames=P.simulate(64, 0.0, 3000, 0.05, snap=3000, seed=7)[0], times=np.array([0, 150.0])), os.path.join(d, "s.npz"))[1])))
cli = lambda *a: subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "phase.py"), *a], capture_output=True, text=True)
check("CLI: coarsen and compare print valid JSON", all(r.returncode == 0 and json.loads(r.stdout) for r in (cli("coarsen", p), cli("compare", p, p2))))
print(f"\n{ok} checks passed")
