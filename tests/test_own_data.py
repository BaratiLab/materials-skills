"""The "Use your own data" sections of the tutorials: commands accept the column names the tutorials say are free, and the names they say are fixed are really required.
Run: python tests/test_own_data.py   (numpy for some checks; RDKit for the polymer and ionic-liquid ones, which are skipped without it)"""
import csv, json, os, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def has(mod):
    try: __import__(mod); return True
    except ImportError: return False
def run(skill, script, *args, cwd=None):
    r = subprocess.run([sys.executable, "-W", "ignore", os.path.join(ROOT, "skills", skill, "scripts", script), *map(str, args)], capture_output=True, text=True, cwd=cwd)
    return r.returncode, r.stdout, r.stderr
def write(path, header, rows):
    with open(path, "w", newline="") as f: w = csv.writer(f); w.writerow(header); w.writerows(rows)
tmp = tempfile.mkdtemp(); p = lambda n: os.path.join(tmp, n)
# materials-data, materials-eval, candidate-selection: free column names
write(p("gaps.csv"), ["formula", "gap"], [("NaCl", 8.5), ("KCl", 8.4), ("GaAs", 1.4), ("Si", 1.1), ("MgO", 7.8)])
rc, out, _ = run("materials-data", "matdata.py", "summary", p("gaps.csv"), "--comp", "formula", "--target", "gap")
check("materials-data summary reads a formula column with any name", rc == 0 and json.loads(out)["rows"] == 5)
write(p("preds.csv"), ["truth", "model_a", "model_b"], [(1, 1.1, 0.5), (2, 2.1, 2.9), (3, 2.8, 3.5), (4, 4.2, 3.1), (5, 5.1, 6.0), (6, 5.7, 6.4)])
rc, out, _ = run("materials-eval", "mateval.py", "metrics", p("preds.csv"), "--true", "truth", "--pred", "model_a")
check("materials-eval metrics reads any true and predicted columns", rc == 0 and "mae" in out)
write(p("cands.csv"), ["name", "score", "unc"], [("A", 1.0, 0.1), ("B", 0.9, 0.5), ("C", 0.8, 0.2), ("D", 0.7, 0.9)])
rc, out, _ = run("candidate-selection", "select_batch.py", "pick", p("cands.csv"), "--id", "name", "--max", "score", "--sigma", "unc", "--k", 2)
check("candidate-selection names every column on the command line", rc == 0 and len(json.loads(out)["batch"]) == 2)
# phase-stability: fixed names
write(p("ph.csv"), ["formula", "energy_per_atom_eV"], [("Cu", -0.01), ("Au", -0.0001), ("CuAu", -0.005)])
rc, out, _ = run("phase-stability", "stability.py", "formation", p("ph.csv"))
check("phase-stability reads formula and energy_per_atom_eV", rc == 0 and "CuAu" in out)
write(p("ph_bad.csv"), ["compound", "energy"], [("Cu", -0.01), ("Au", -0.0001), ("CuAu", -0.005)])
rc, _, err = run("phase-stability", "stability.py", "formation", p("ph_bad.csv"))
check("phase-stability fails clearly when the fixed names are missing", rc != 0)
# catalyst-screening: material column required, descriptors named as in the reaction table
write(p("e.csv"), ["material", "facet", "E_CO", "E_H"], [("Cu", "111", -0.6, 0.4), ("Pt", "111", -1.4, -0.1)])
rc, out, _ = run("catalyst-screening", "screen.py", "screen", p("e.csv"), "--reaction", "CO2RR")
check("catalyst-screening reads material, facet and descriptor columns", rc == 0 and json.loads(out)["rows"] == 2)
write(p("e_bad.csv"), ["name", "E_CO"], [("Cu", -0.6)])
check("catalyst-screening needs a material column", run("catalyst-screening", "screen.py", "screen", p("e_bad.csv"), "--reaction", "CO2RR")[0] != 0)
# membrane-nanopore: water and ion columns
write(p("cross.csv"), ["water", "ion"], [(10, 0), (12, 0), (9, 1), (11, 0), (10, 0), (13, 0), (8, 0), (12, 1)])
rc, out, _ = run("membrane-nanopore", "membrane.py", "flux", p("cross.csv"), "--area-nm2", 4, "--time-ns", 8, "--dp-bar", 100, "--c-feed", 0.6)
check("membrane-nanopore flux reads water and ion counts", rc == 0 and "permeance_L_m2_h_bar" in out)
# thermal-transport-md: --x and --t rename the profile columns
write(p("prof.csv"), ["pos", "temp"], [(i * 2.0, 100 - 0.1 * i * 2.0) for i in range(50)])
rc, out, _ = run("thermal-transport-md", "thermal.py", "nemd", p("prof.csv"), "--x", "pos", "--t", "temp", "--flux-W-m2", 1e9, "--fit", 0.1, 0.9)
check("thermal-transport-md nemd accepts other x and temperature column names", rc == 0 and "kappa_W_mK" in out)
write(p("flux.csv"), ["a", "b", "c"], [(0.1, 0.2, 0.3)] * 200)
check("thermal-transport-md green-kubo needs Jx, Jy and Jz", run("thermal-transport-md", "thermal.py", "green-kubo", p("flux.csv"), "--dt-ps", 0.01, "--volume", 1000, "--temp", 60)[0] != 0)
# ion-nanoconfinement, polymer-md, water, lint: free names
write(p("ions.csv"), ["height"], [(i % 30 + 0.5,) for i in range(300)])
rc, out, _ = run("ion-nanoconfinement", "ions.py", "profile", p("ions.csv"), "--z", "height", "--width", 30, "--area", 900, "--frames", 10)
check("ion-nanoconfinement profile reads the position column named with --z", rc == 0 and "bins" in out)
write(p("rho.csv"), ["rho"], [(1.0 + 0.0001 * (i % 5),) for i in range(200)])
check("polymer-md converge reads the column named with --col", run("polymer-md", "polymd.py", "converge", p("rho.csv"), "--col", "rho")[0] == 0)
write(p("cool.csv"), ["temp", "dens"], [(t, 1.1 - 0.0002 * (t - 200) if t < 380 else 1.1 - 0.0002 * 180 - 0.0006 * (t - 380)) for t in range(200, 560, 20)])
check("polymer-md tg reads the columns named with --t and --y", run("polymer-md", "polymd.py", "tg", p("cool.csv"), "--t", "temp", "--y", "dens")[0] == 0)
write(p("vol.csv"), ["V"], [(6500 + (i % 7) * 10.0,) for i in range(500)])
check("water-model-validation density reads the column named with --volume", run("water-model-validation", "water.py", "density", p("vol.csv"), "--volume", "V", "--molecules", 216)[0] == 0)
write(p("conv.csv"), ["rc", "e"], [(4, -0.06), (6, -0.07), (8, -0.081), (10, -0.0863), (12, -0.0864)])
check("simulation-input-lint convergence reads columns named with --x and --y", run("simulation-input-lint", "lint.py", "convergence", p("conv.csv"), "--x", "rc", "--y", "e", "--tol", 0.001)[0] == 0)
# xc-functional-check: fixed names
write(p("xc.csv"), ["dataset", "reaction", "reference", "PBE", "mine"], [("A", f"r{i}", float(i), i + 0.5, i + 0.1) for i in range(6)])
check("xc-functional-check errors reads dataset, reaction, reference and functional columns", run("xc-functional-check", "xc.py", "errors", p("xc.csv"), "--baseline", "PBE")[0] == 0)
write(p("xc_bad.csv"), ["set", "rxn", "ref", "PBE"], [("A", "r1", 1.0, 1.5)])
check("xc-functional-check errors fails when the fixed names are missing", run("xc-functional-check", "xc.py", "errors", p("xc_bad.csv"), "--baseline", "PBE")[0] != 0)
# adsorption-energy-ml: fixed names for the text table
write(p("sys.csv"), ["adsorbate", "bulk", "miller", "connections"], [("CO", "Pt3Ni", "111", "Pt,Pt,Ni")])
check("adsorption-energy-ml text-table reads adsorbate, bulk, miller and connections", run("adsorption-energy-ml", "adsml.py", "text-table", p("sys.csv"), "--out", p("t.csv"))[0] == 0)
# numpy-file contracts
if has("numpy"):
    import numpy as np
    np.savez(p("traj.npz"), positions=np.array([[[0, 0, 0], [1.4, 0, 0]], [[0, 0, 0], [1.45, 0, 0]]]), symbols=np.array(["C", "C"]))
    check("mlff-md-stability stability reads an npz with positions and symbols", run("mlff-md-stability", "mlffmd.py", "stability", p("traj.npz"), "--dt-fs", 1)[0] == 0)
    np.savez(p("pred.npz"), E_true=np.zeros(3), E_pred=np.ones(3) * 0.01, F_true=np.zeros((3, 2, 3)), F_pred=np.ones((3, 2, 3)) * 0.02)
    check("mlff-md-stability errors reads E_true, E_pred, F_true and F_pred", run("mlff-md-stability", "mlffmd.py", "errors", p("pred.npz"))[0] == 0)
    fr = np.random.default_rng(0).normal(size=(5, 16, 16)); np.savez(p("pf.npz"), frames=fr, times=np.arange(5.0))
    check("phase-field analyze reads an npz with frames", run("phase-field", "phase.py", "analyze", p("pf.npz"))[0] == 0)
    np.savez(p("pf_bad.npz"), data=fr)
    check("phase-field analyze needs the frames key", run("phase-field", "phase.py", "analyze", p("pf_bad.npz"))[0] != 0)
# rdkit-based: free SMILES column names
if has("rdkit"):
    write(p("pol.csv"), ["repeat_unit", "gap"], [("*CC*", 6.9), ("*CC(*)C", 6.5), ("*CC(*)Cl", 5.9), ("*CC(*)c1ccccc1", 4.2), ("*CC(*)O", 6.0), ("*CC(*)F", 6.2)])
    check("polymer-property-ml summary reads the SMILES column named with --smiles", run("polymer-property-ml", "transpolymer.py", "summary", p("pol.csv"), "--smiles", "repeat_unit", "--target", "gap")[0] == 0)
    write(p("il.csv"), ["salt"], [("CCCCn1cc[n+](C)c1.F[B-](F)(F)F",), ("CCn1cc[n+](C)c1.CC(=O)[O-]",), ("CCCC[N+](C)(C)C.F[P-](F)(F)(F)(F)F",), ("CCCC[n+]1ccccc1.F[B-](F)(F)F",), ("CCCCCCn1cc[n+](C)c1.CC(=O)[O-]",), ("CCCC[P+](CCCC)(CCCC)CCCC.F[B-](F)(F)F",)])
    check("ionic-liquid-co2 split reads the SMILES column named with --smiles", run("ionic-liquid-co2", "ilco2.py", "split", p("il.csv"), "--smiles", "salt", "--by", "il", "--k", 2, "--out", p("f.csv"))[0] == 0)
write(p("hint.csv"), ["alpha", "beta"], [(1, 2), (3, 4), (5, 7), (6, 9)])
for sk, sc, args in [("materials-eval", "mateval.py", ["metrics", p("hint.csv"), "--true", "nope", "--pred", "beta"]), ("materials-data", "matdata.py", ["summary", p("hint.csv"), "--target", "nope"])]:
    rc, _, err = run(sk, sc, *args)
    check(f"{sc} names the columns of the file when a column name is wrong", rc != 0 and "alpha, beta" in err)
print(f"\n{ok} own-data checks passed")
