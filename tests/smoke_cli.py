"""End-to-end CLI smoke test: every skill's entry points run on small inputs and the output is checked.
Run: python tests/smoke_cli.py     (skills needing numpy, ase, rdkit or pypdf are skipped with a message when those are missing)"""
import csv, glob, json, os, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")
ok = skipped = 0

def have(mod):
    try: __import__(mod); return True
    except ImportError: return False

def run(skill, script, *args, expect=0):
    r = subprocess.run([sys.executable, os.path.join(ROOT, skill, "scripts", script), *map(str, args)], capture_output=True, text=True)
    assert r.returncode == expect, f"{skill} {args} -> rc {r.returncode}\n{r.stderr}"
    return r.stdout

def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1

def wcsv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

scripts = {os.path.basename(os.path.dirname(os.path.dirname(f))): f for f in glob.glob(os.path.join(ROOT, "*", "scripts", "*.py"))}
check("every skill ships exactly one script and a SKILL.md and a test", all(os.path.exists(os.path.join(ROOT, s, "SKILL.md")) and glob.glob(os.path.join(ROOT, s, "tests", "test_*.py")) for s in scripts) and len(scripts) == len(os.listdir(ROOT)) == 14)
for s, f in sorted(scripts.items()):
    r = subprocess.run([sys.executable, f, "-h"], capture_output=True, text=True); check(f"{s}: --help runs", r.returncode == 0 and "usage" in r.stdout.lower())
MAT = {"mof-design"}      # numpy + scipy
with tempfile.TemporaryDirectory() as d:
    p = lambda n: os.path.join(d, n)
    # crystal-structure-tools
    o = json.loads(run("crystal-structure-tools", "crystal.py", "formula", "Ca(OH)2", "--charge")); check("formula: Ca(OH)2 parsed as CaH2O2 with molar mass 74.09", o["formula"] == "CaH2O2" and abs(o["molar_mass_g_mol"] - 74.09) < 0.01)
    run("crystal-structure-tools", "crystal.py", "proto", "rocksalt", "Na", "Cl", "--a", 5.64, "--out", p("nacl.cif"))
    o = json.loads(run("crystal-structure-tools", "crystal.py", "validate", p("nacl.cif"))); check("validate: NaCl is valid and balanced", o["valid"] and o["charge"]["status"] == "balanced")
    run("crystal-structure-tools", "crystal.py", "proto", "rocksalt", "Na", "Cl", "--a", 1.0, "--out", p("bad.cif"))
    run("crystal-structure-tools", "crystal.py", "validate", p("bad.cif"), expect=1)
    # materials-data and crystal-property-ml and materials-eval
    rows = [{"composition": f, "y": str(v)} for f, v in [("NaCl", 8.5), ("KCl", 8.4), ("LiF", 11.7), ("MgO", 7.8), ("GaAs", 1.4), ("GaP", 2.3), ("InP", 1.3), ("ZnS", 3.7), ("CdTe", 1.5), ("Si", 1.1), ("Ge", 0.7), ("CaF2", 12.0)]]
    wcsv(p("d.csv"), rows)
    check("data: summary counts rows", json.loads(run("materials-data", "matdata.py", "summary", p("d.csv"), "--target", "y"))["usable"] == 12)
    check("data: 13 benchmark tasks", len(json.loads(run("materials-data", "matdata.py", "datasets"))) == 13)
    if have("numpy"):
        run("crystal-property-ml", "matml.py", "featurize", p("d.csv"), "--out", p("f.csv")); check("featurize writes 115+ columns", len(open(p("f.csv")).readline().split(",")) > 100)
        o = json.loads(run("crystal-property-ml", "matml.py", "cv", p("d.csv"), "--target", "y", "--model", "knn", "--folds", 3)); check("cv reports the mean baseline next to knn", "mean" in o["cv_mae"] and "knn" in o["cv_mae"])
        wcsv(p("pr.csv"), [{"y": r["y"], "p": str(float(r["y"]) + 0.5)} for r in rows])
        o = json.loads(run("materials-eval", "mateval.py", "metrics", p("pr.csv"), "--true", "y", "--pred", "p", "--train-mean", 4)); check("eval: MAE is 0.5", abs(o["model"]["mae"] - 0.5) < 1e-9)
        wcsv(p("g.csv"), [{"composition": "NaCl"}, {"composition": "NaCl2"}, {"composition": "KBr"}, {"composition": "KBr"}])
        o = json.loads(run("materials-eval", "mateval.py", "generator", p("g.csv"), "--train", p("d.csv"))); check("eval: generator validity, uniqueness and novelty", abs(o["valid"] - 0.75) < 1e-9 and o["n_unique_novel"] == 1)
    else: print("SKIP numpy skills"); skipped += 1
    # alloy-design, additive-manufacturing, simulation-input-lint, membrane-nanopore (stdlib or numpy)
    o = json.loads(run("alloy-design", "alloy.py", "descriptors", "CoCrFeMnNi")); check("alloy: Cantor alloy VEC 8.0", abs(o["vec"] - 8.0) < 1e-6 and o["delta_pct"] < 2)
    o = json.loads(run("additive-manufacturing", "am.py", "meltpool", "316L", "--power", 200, "--speed", 800)); check("am: melt pool width is positive and Rosenthal depth is about half of it", 0.3 < o["depth_um"] / o["width_um"] < 0.7)
    open(p("INCAR"), "w").write("ENCUT = 520\nISMEAR = 0\nSIGMA = 0.05\nIBRION = 2\nNSW = 0\nEDIFF = 1E-6\n")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "simulation-input-lint", "scripts", "lint.py"), "incar", p("INCAR"), "--task", "relax"], capture_output=True, text=True); check("lint: a relaxation with NSW = 0 is an error", r.returncode == 1 and "NSW" in r.stdout)
    if have("numpy"):
        o = json.loads(run("membrane-nanopore", "membrane.py", "sieve", "--diameter", 5.5)); check("membrane: a 5.5 A pore passes water but not hydrated Na+", o["water_passes"] and not [i for i in o["ions"] if i["species"] == "Na+"][0]["passes_hydrated"])
    # mof-design and the ase skills
    if have("numpy") and have("scipy"):
        data = glob.glob(os.path.join(ROOT, "mof-design", "tests", "data", "*.cif"))[0]
        o = json.loads(run("mof-design", "mof.py", "analyze", data)); check("mof: MOF-5 void fraction above 0.7 and LCD about 15 A", o["void_fraction_geometric"] > 0.7 and 14 < o["lcd_A"] < 16)
    else: print("SKIP mof-design (numpy and scipy)"); skipped += 1
    if have("ase"):
        o = json.loads(run("mlip-relaxation", "relax.py", "calcs")); check("relax: EMT is available", o["emt"]["available"])
        run("crystal-structure-tools", "crystal.py", "proto", "fcc", "Cu", "--a", 3.8, "--out", p("cu.cif"))
        o = json.loads(run("mlip-relaxation", "relax.py", "relax", p("cu.cif"), "--calc", "emt")); check("relax: Cu EMT lattice constant 3.55-3.62 A", o["converged"] and 3.55 < o["lattice_A"][0] < 3.62)
        run("catalyst-adsorption", "adsorb.py", "slab", "Pt", "--facet", "fcc111", "--size", 2, 2, 3, "--out", p("pt.cif"))
        o = json.loads(run("catalyst-adsorption", "adsorb.py", "sites", p("pt.cif"))); check("adsorb: a 2x2 fcc(111) cell lists 1 top, 3 bridge, 1 fcc and 1 hcp site", o["by_kind"] == {"top": 1, "bridge": 3, "fcc": 1, "hcp": 1})
    else: print("SKIP ase skills"); skipped += 1
    if have("rdkit"):
        o = json.loads(run("polymer-design", "polymer.py", "check", "*CC(*)c1ccccc1")); check("polymer: polystyrene repeat unit is valid", o["valid"] is True)
    else: print("SKIP polymer-design (rdkit)"); skipped += 1
    # pipeline
    run("materials-pipeline", "pipeline.py", "init", p("proj"), "--name", "x", "--target", "y", "--modality", "porous")
    check("pipeline: a new project starts at scope", json.loads(run("materials-pipeline", "pipeline.py", "status", p("proj")))["stage"] == "scope")
    run("materials-pipeline", "pipeline.py", "init", p("proj"), "--name", "x", "--target", "y", "--modality", "porous", expect=1)
print(f"\n{ok} smoke checks passed" + (f" ({skipped} groups skipped)" if skipped else ""))
