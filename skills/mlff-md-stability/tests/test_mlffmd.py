"""Run: python tests/test_mlffmd.py   (numpy; smoothness needs ase). Synthetic trajectories with known behaviour."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try: import numpy as np
except ImportError: print("SKIP: numpy is required"); sys.exit(0)
import mlffmd as M

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

d = tempfile.mkdtemp(); rng = np.random.default_rng(0)
Ft = rng.normal(size=(10, 5, 3)); np.savez(os.path.join(d, "p.npz"), F_true=Ft, F_pred=Ft + 0.002, E_true=np.zeros(10), E_pred=np.full(10, 0.05))
e = M.errors(os.path.join(d, "p.npz"))
check("errors: force MAE 2 meV/A, energy MAE 10 meV/atom (0.05 eV over 5 atoms), cosine ~1", abs(e["force_mae_meV_A"] - 2.0) < 1e-6 and abs(e["energy_mae_meV_atom"] - 10.0) < 1e-6 and e["force_cosine_mean"] > 0.99)
# water-like molecule: O-H bonds 0.96 A
x0 = np.array([[0, 0, 0], [0.96, 0, 0], [-0.24, 0.93, 0]], float); sym = ["O", "H", "H"]
stable = np.array([x0 + rng.normal(scale=0.02, size=x0.shape) for _ in range(200)]); stable[0] = x0
blow = stable.copy(); blow[120:, 1, 0] += np.linspace(0, 2.0, 80)
s1 = M.stability(stable, sym, None, 0.5); s2 = M.stability(blow, sym, None, 0.5)
check("stability: small vibrations stay stable over 200 frames", s1["stable"] and s1["bonds"] == 2)
check("stability: a bond stretching by 2 A collapses after frame 120", not s2["stable"] and 120 < s2["collapse_frame"] < 145 and s2["collapse_time_ps"] == round(s2["collapse_frame"] * 0.5 / 1000, 4))
t = np.linspace(0, 10, 101)
check("drift: 0.21 eV over 10 ps on 21 atoms -> 1 meV/atom/ps", abs(M.drift(t, -100 + 0.021 * t, 21)["drift_meV_atom_ps"] - 1.0) < 1e-6)
# periodic fcc-like lattice RDF: identical trajectories -> zero difference; first peak at nearest-neighbour distance
a = 3.6; base = np.array([[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]]); cells = np.array([[i, j, k] for i in range(3) for j in range(3) for k in range(3)])
lat = ((cells[:, None, :] + base[None]) .reshape(-1, 3)) * a; cell = np.eye(3) * 3 * a
tr = np.array([lat + rng.normal(scale=0.05, size=lat.shape) for _ in range(3)])
r = M.rdf_compare((tr, cell, None), (tr, cell, None), 6.0, 120)
check("rdf: identical trajectories differ by 0; first peak at a/sqrt2 = 2.55 A", r["rdf_mae"] == 0 and abs(r["first_peak_A"][0] - a / 2 ** 0.5) < 0.1)
hot = np.array([lat + rng.normal(scale=0.3, size=lat.shape) for _ in range(3)])
check("rdf: a disordered trajectory differs", M.rdf_compare((tr, cell, None), (hot, cell, None))["rdf_mae"] > 0.1)
check("errors: an npz without arrays raises", (np.savez(os.path.join(d, "x.npz"), a=np.zeros(2)), raises(M.errors, os.path.join(d, "x.npz")))[1])
try:
    import warnings; warnings.filterwarnings("ignore")
    from ase.build import bulk
    from ase.io import write
    cu = bulk("Cu", "fcc", a=3.61, cubic=True).repeat(2); write(os.path.join(d, "cu.cif"), cu)
    sm = M.smoothness(os.path.join(d, "cu.cif"), "emt", 0.01, 8)
    check("smoothness: EMT copper gives a positive, consistent |dF|/|dx|", sm["dF_dx_mean_eV_A2"] > 0.5 and sm["dF_dx_cv"] < 0.5)
except ImportError:
    print("SKIP smoothness (ase)")
print(f"\n{ok} checks passed")
