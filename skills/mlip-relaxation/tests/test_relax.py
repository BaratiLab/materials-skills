"""Run: python tests/test_relax.py   (needs ase; scipy optional; mace-torch not needed)"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts")); sys.path.insert(0, os.path.join(HERE, "..", "..", "crystal-structure-tools", "scripts"))
try: import ase, numpy  # noqa
except ImportError: print("SKIP: ase is required (pip install ase)"); sys.exit(0)
import relax as R, crystal as C

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

d = tempfile.mkdtemp()
def make(proto, sp, a, name):
    L, s = C.build_proto(proto, sp, a); p = os.path.join(d, name); C.write_cif(p, name, L, s); return p
cu = make("fcc", ["Cu"], 3.70, "cu.cif")
r = R.relax(cu, "emt", out=os.path.join(d, "cu_r.cif"), fmax=0.005)
a = r["lattice_A"][0]
check("Cu relaxes to the EMT lattice constant 3.59 A (experiment 3.615)", r["converged"] and abs(a - 3.59) < 0.03)
check("relaxation lowers the energy and the pressure goes to ~0", r["energy_change_eV_per_atom"] < 0 and abs(r["after"]["pressure_GPa"]) < 0.1)
check("a stretched cell shrinks (volume change negative)", r["volume_change_pct"] < -5)
check("result names the calculator", r["calculator"] == "emt")
check("relaxed CIF is written and re-readable", C.analyse(r["written"])["sites"] == 4)
rf = R.relax(cu, "emt", fixed_cell=True)
check("fixed cell keeps the volume", abs(rf["volume_change_pct"]) < 1e-6 and not rf["cell_relaxed"])
rr = R.relax(make("fcc", ["Cu"], 3.59, "cu2.cif"), "emt", fixed_cell=True, rattle=0.08, seed=1)
check("rattled atoms relax back: max force below fmax", rr["converged"] and rr["after"]["max_force_eV_A"] < 0.03 and rr["before"]["max_force_eV_A"] > 0.05)
e = R.eos(make("fcc", ["Cu"], 3.59, "cu3.cif"), "emt")
check("EOS: Cu bulk modulus 120-150 GPa (experiment 140)", 120 < e["B0_GPa"] < 150)
check("EOS: minimum within 1% of the input volume at the EMT lattice constant", abs(e["lattice_scale_to_minimum"] - 1) < 0.01)
check("EOS: nine energy-volume points", len(e["points"]) == 9)
al = R.eos(make("fcc", ["Al"], 4.05, "al.cif"), "emt")
check("EOS: Al is softer than Cu, and EMT underestimates it (35 GPa vs 76 experiment)", 30 < al["B0_GPa"] < 40 and al["B0_GPa"] < e["B0_GPa"])
from ase.build import bulk
from ase.calculators.emt import EMT
from ase.eos import EquationOfState
at = bulk("Cu", "fcc", a=3.59, cubic=True); VV, EE = [], []
for sc in numpy.linspace(-0.06, 0.06, 9):
    x = at.copy(); x.set_cell(at.cell * (1 + sc), scale_atoms=True); x.calc = EMT(); VV.append(x.get_volume()); EE.append(x.get_potential_energy())
ref_B = EquationOfState(VV, EE, eos="birchmurnaghan").fit()[2] / 0.006241509
check("EOS fit agrees with ASE's own Birch-Murnaghan fit within 1%", abs(e["B0_GPa"] - ref_B) / ref_B < 0.01)
check("birch-murnaghan returns E0 at V0", abs(R.birch_murnaghan(10.0, -3.0, 10.0, 0.5, 4.0) + 3.0) < 1e-12)
check("EMT refuses iron with a helpful message", raises(R.load, make("bcc", ["Fe"], 2.87, "fe.cif"), "emt"))
check("unknown calculator raises", raises(R.get_calc, "lj"))
check("EOS needs at least five points", raises(R.eos, cu, "emt", 0.05, 3))
check("calcs lists emt as available", R.calcs()["emt"]["available"])
nonconv = R.relax(make("fcc", ["Cu"], 3.0, "cu4.cif"), "emt", fmax=1e-9, steps=3)
check("non-convergence is reported with a warning", not nonconv["converged"] and "warning" in nonconv)
try: import mace  # noqa
except ImportError: print("SKIP: mace-torch not installed, so the stdout-cleanliness check for mace-mp is skipped")
else:
    import json, subprocess
    out = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "relax.py"), "energy", make("fcc", ["Cu"], 3.6, "cu5.cif"), "--calc", "mace-mp"], capture_output=True, text=True)
    check("mace-mp keeps stdout pure JSON (library notices go to stderr)", out.returncode == 0 and json.loads(out.stdout)["calculator"] == "mace-mp")
print(f"\n{ok} checks passed")
