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
check("every skill ships exactly one script and a SKILL.md and a test", all(os.path.exists(os.path.join(ROOT, s, "SKILL.md")) and glob.glob(os.path.join(ROOT, s, "tests", "test_*.py")) for s in scripts) and len(scripts) == len(os.listdir(ROOT)) == 29)
for s, f in sorted(scripts.items()):
    r = subprocess.run([sys.executable, f, "-h"], capture_output=True, text=True); check(f"{s}: --help runs", r.returncode == 0 and "usage" in r.stdout.lower())
MAT = {"mof-design"}      # numpy + scipy
with tempfile.TemporaryDirectory() as d:
    p = lambda n: os.path.join(d, n)
    # crystal-structure-tools
    o = json.loads(run("crystal-structure-tools", "crystal.py", "formula", "Ca(OH)2", "--charge")); check("formula: Ca(OH)2 parsed as CaH2O2 with molar mass 74.09", o["formula"] == "CaH2O2" and abs(o["molar_mass_g_mol"] - 74.09) < 0.01)
    if have("numpy"):   # proto, validate and CIF writing need numpy
        run("crystal-structure-tools", "crystal.py", "proto", "rocksalt", "Na", "Cl", "--a", 5.64, "--out", p("nacl.cif"))
        o = json.loads(run("crystal-structure-tools", "crystal.py", "validate", p("nacl.cif"))); check("validate: NaCl is valid and balanced", o["valid"] and o["charge"]["status"] == "balanced")
        run("crystal-structure-tools", "crystal.py", "proto", "rocksalt", "Na", "Cl", "--a", 1.0, "--out", p("bad.cif"))
        run("crystal-structure-tools", "crystal.py", "validate", p("bad.cif"), expect=1)
    else: print("SKIP crystal-structure-tools proto and validate (numpy)"); skipped += 1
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
    # catalyst-screening (stdlib) and the text/split parts of adsorption-energy-ml and polymer-property-ml
    wcsv(p("e.csv"), [{"material": "Pb3Y", "facet": "111", "E_CO": "-0.7384", "E_H": "0.3791", "formation_energy_eV_atom": "-0.287"}, {"material": "Tl3La", "facet": "111", "E_CO": "-0.613", "E_H": "0.2369", "formation_energy_eV_atom": "-0.347"}])
    o = json.loads(run("catalyst-screening", "screen.py", "screen", p("e.csv"), "--reaction", "CO2RR")); check("screen: Pb3Y passes CO2RR, Tl3La is a near miss", o["materials_with_a_passing_facet"] == ["Pb3Y"] and o["near_misses"][0]["material"] == "Tl3La")
    # phase-stability and candidate-selection (stdlib)
    wcsv(p("ph.csv"), [{"formula": f, "energy_per_atom_eV": e} for f, e in (("Cu", 0), ("Zn", 0), ("CuZn", -0.5), ("Cu3Zn", -0.1))])
    o = json.loads(run("phase-stability", "stability.py", "hull", p("ph.csv"), "--candidates", "Cu3Zn")); check("stability: Cu3Zn is 0.15 eV/atom above the hull", abs(o["results"][0]["e_above_hull_eV"] - 0.15) < 1e-9)
    wcsv(p("sel.csv"), [{"id": "a", "gap": 3.0, "ehull": 0.0}, {"id": "b", "gap": 4.0, "ehull": 0.1}, {"id": "c", "gap": 2.0, "ehull": 0.2}])
    o = json.loads(run("candidate-selection", "select_batch.py", "pareto", p("sel.csv"), "--max", "gap", "--min", "ehull")); check("select: c is dominated, a and b are on front 1", sorted(o["front_1"]) == ["a", "b"])
    run("phase-stability", "stability.py", "hull", p("ph.csv"), "--candidates", "Nope", expect=1)
    o = json.loads(run("catalyst-screening", "screen.py", "orr", "--g-oh", 0.8)); check("screen: ORR limiting potential 0.80 V at dG_OH 0.8 eV", abs(o["limiting_potential_V"] - 0.8) < 1e-9)
    wcsv(p("s.csv"), [{"adsorbate": a, "bulk": b, "miller": "111", "site": b[:2]} for a in ("*CO", "*OH", "*H", "*O", "*N") for b in ("Pt3Ni", "Pd3Cu", "Ni3Fe", "Cu3Au", "Ag3Pt")])
    run("adsorption-energy-ml", "adsml.py", "text-table", p("s.csv"), "--out", p("t.csv")); check("adsml: CatBERTa-style text has three </s>-separated sections", next(csv.DictReader(open(p("t.csv"))))["text"].count("</s>") == 2)
    o = json.loads(run("adsorption-energy-ml", "adsml.py", "split", p("s.csv"), "--by", "both", "--out", p("sp.csv"))); check("adsml: OOD split has no leakage", o["leakage_rows"] == 0)
    o = json.loads(run("polymer-property-ml", "transpolymer.py", "tokenize", "*CC(*)c1ccccc1")); check("transpolymer: polystyrene tokenizes losslessly into 14 tokens", o["lossless"] and o["n_tokens"] == 14)
    if have("rdkit") and have("numpy"):
        wcsv(p("poly.csv"), [{"smiles": u, "y": str(i)} for i, u in enumerate(["*CC*", "*CC(C)*", "*CC(*)c1ccccc1", "*CC(*)Cl", "*CC(*)O", "*CCO*"])])
        o = json.loads(run("polymer-property-ml", "transpolymer.py", "split", p("poly.csv"), "--k", 3, "--out", p("pf.csv"))); check("transpolymer: grouped folds over 6 polymers", o["distinct_polymers"] == 6 and sum(o["fold_sizes"]) == 6)
    else: print("SKIP polymer-property-ml split (rdkit, numpy)"); skipped += 1
    # the MD, electronic-structure and microstructure skills
    o = json.loads(run("polymer-md", "polymd.py", "box", "--unit-mass", 104.15, "--units", 40, "--chains", 10, "--density", 1.05)); check("polymer-md: 10 PS 40-mers at 1.05 g/cm3 fit a 40.4 A cell", abs(o["edge_A"] - 40.38) < 0.05)
    o = json.loads(run("xc-functional-check", "xc.py", "constraints", "--form", "pbe")); check("xc: PBE meets the uniform-gas limit and the local Lieb-Oxford bound", o["uniform_gas_limit"] and o["lieb_oxford_local_bound_1.804"])
    o = json.loads(run("water-model-validation", "water.py", "hvap", "--e-liq", -41.5, "--e-gas", 0)); check("water: dHvap = 41.5 + RT", abs(o["hvap_kJ_mol"] - 43.979) < 1e-3)
    wcsv(p("sz.csv"), [{"L_nm": str(L), "kappa": str(1 / (0.01 + 0.5 / L))} for L in (50, 100, 200, 400)])
    o = json.loads(run("thermal-transport-md", "thermal.py", "size", p("sz.csv"))); check("thermal: 1/L extrapolation gives kappa_inf = 100", abs(o["kappa_inf"] - 100) < 1e-6)
    if have("numpy"):
        o = json.loads(run("ion-nanoconfinement", "ions.py", "debye", "--conc", 0.1)); check("ions: Debye length of 0.1 M 1:1 is 0.96 nm", abs(o["debye_length_nm"] - 0.961) < 0.005)
        o = json.loads(run("phase-field", "phase.py", "spinodal", "--c0", 0.0)); check("phase-field: a symmetric mixture is inside the spinodal", o["inside_spinodal"])
    else: print("SKIP numpy MD skills"); skipped += 1
    if have("rdkit"):
        o = json.loads(run("ionic-liquid-co2", "ilco2.py", "parse", "CCCCn1cc[n+](C)c1.F[B-](F)(F)F")); check("ionic-liquid: [BMIM][BF4] is neutral", o["neutral"])
    else: print("SKIP ionic-liquid-co2 (rdkit)"); skipped += 1
    if have("ase") and have("numpy"):
        run("crystal-structure-tools", "crystal.py", "proto", "rocksalt", "Na", "Cl", "--a", 5.64, "--out", p("aug_src.cif"))
        o = json.loads(run("crystal-augmentation", "augment.py", "augment", p("aug_src.cif"), "--out", p("aug"), "--ops", "rotate,translate")); check("augment: two children with lineage", o["children"] == 2)
        o = json.loads(run("crystal-text", "crystext.py", "describe", p("aug_src.cif"))); check("crystal-text: description names the formula", "Formula: ClNa" in o["text"] or "Formula: NaCl" in o["text"])
    else: print("SKIP crystal-augmentation and crystal-text (ase)"); skipped += 1
    # pipeline
    run("materials-pipeline", "pipeline.py", "init", p("proj"), "--name", "x", "--target", "y", "--modality", "framework")
    check("pipeline: a new project starts at scope", json.loads(run("materials-pipeline", "pipeline.py", "status", p("proj")))["stage"] == "scope")
    run("materials-pipeline", "pipeline.py", "init", p("proj"), "--name", "x", "--target", "y", "--modality", "framework", expect=1)
print(f"\n{ok} smoke checks passed" + (f" ({skipped} groups skipped)" if skipped else ""))
