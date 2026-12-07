"""End-to-end flow test: drives real projects through materials-pipeline using the actual scripts of each skill,
so the hand-offs between skills (file formats, column names) are tested, not just each skill alone.
Training tables used for the predict stages are small and synthetic, by design: this tests plumbing, not chemistry.
Run: python tests/test_flow.py      (needs numpy and ase; the catalyst and crystal flows are skipped without ase, the polymer and solvent flows without RDKit)"""
import csv, json, os, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")
ok = 0

def run(skill, script, *args):
    r = subprocess.run([sys.executable, os.path.join(ROOT, skill, "scripts", script), *map(str, args)], capture_output=True, text=True)
    assert r.returncode == 0, f"{skill} {script} {args}\n{r.stderr}"
    return r.stdout

def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1

def wcsv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def rcsv(path): return list(csv.DictReader(open(path)))
pipe = lambda *a: run("materials-pipeline", "pipeline.py", *a)
status = lambda d: json.loads(pipe("status", d))
try: import numpy, ase; HAVE = True
except ImportError: HAVE = False
try: import numpy
except ImportError: print("SKIP: numpy is required"); sys.exit(0)
try: import rdkit; HAVE_RDKIT = True
except ImportError: HAVE_RDKIT = False
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "tutorials", "data")

SYN = [("NaCl", 8.5), ("KCl", 8.4), ("LiF", 11.7), ("MgO", 7.8), ("GaAs", 1.4), ("GaP", 2.3), ("InP", 1.3), ("ZnS", 3.7), ("CdTe", 1.5), ("Si", 1.1), ("Ge", 0.7), ("CaF2", 12.0)]   # synthetic labels for plumbing only

with tempfile.TemporaryDirectory() as t:
    p = lambda *n: os.path.join(t, *n)
    wcsv(p("train.csv"), [{"composition": f, "gap": g} for f, g in SYN])
    # ---------------- alloy flow: enumerate -> screen -> predict, with the descriptors coming straight from alloy-design
    d = p("alloy"); pipe("init", d, "--name", "bcc HEA", "--target", "single-phase bcc", "--modality", "alloy")
    run("alloy-design", "alloy.py", "enumerate", "Cr", "Fe", "Mo", "Nb", "Ni", "Ti", "V", "W", "--size", 4, 5, "--top", 10000, "--csv-out", p("enum.csv"))
    n_enum = len(rcsv(p("enum.csv")))
    r = json.loads(pipe("add", d, "--file", p("enum.csv"), "--col", "composition", "--source", "alloy.py enumerate"))
    check("alloy: all C(8,4)+C(8,5)=126 combinations enter the table", r["added"] == n_enum == 126)
    pipe("advance", d); pipe("advance", d)
    check("alloy: the descriptors that came in with the candidates already satisfy the triage requirement", status(d)["stage"] == "triage" and status(d)["missing_for_advance"] == {})
    d_bare = p("alloy_bare"); pipe("init", d_bare, "--name", "bare", "--target", "x", "--modality", "alloy")
    wcsv(p("bare.csv"), [{"composition": r["composition"]} for r in rcsv(p("enum.csv"))[:5]]); pipe("add", d_bare, "--file", p("bare.csv"), "--col", "composition"); pipe("advance", d_bare); pipe("advance", d_bare)
    check("alloy: a candidate list without descriptors is blocked at triage until they are recorded", set(status(d_bare)["missing_for_advance"]) == {"vec", "delta_pct"})
    pipe("record", d_bare, "--stage", "triage", "--file", p("enum.csv"), "--key", "composition", "--cols", "vec,delta_pct")
    check("alloy: recording alloy.py output clears the block", status(d_bare)["missing_for_advance"] == {})
    g = json.loads(pipe("gate", d, "--stage", "triage", "--rule", "vec<6.87", "--rule", "delta_pct<=6.6"))
    exp_keep = sum(1 for r in rcsv(p("enum.csv")) if float(r["vec"]) < 6.87 and float(r["delta_pct"]) <= 6.6)
    check("alloy: the gate keeps exactly the rows that satisfy the Guo bcc and size rules", g["kept"] == exp_keep and 0 < exp_keep < 126)
    pipe("advance", d)
    check("alloy: now at predict, which requires pred_value", status(d)["stage"] == "predict" and "pred_value" in status(d)["missing_for_advance"])
    # ---------------- process flow: a power-speed window becomes candidate parameter sets
    d = p("proc"); pipe("init", d, "--name", "316L window", "--target", "dense tracks", "--modality", "process")
    run("additive-manufacturing", "am.py", "window", "316L", "--power", 100, 400, "--speed", 400, 1600, "--n", 5, "--csv-out", p("map.csv"))
    pts = rcsv(p("map.csv")); [r.update({"setting": f"316L_P{r['power_W']}_v{r['speed_mm_s']}"}) for r in pts]
    wcsv(p("pts.csv"), pts)
    pipe("add", d, "--file", p("pts.csv"), "--col", "setting"); pipe("advance", d); pipe("advance", d)
    pipe("record", d, "--stage", "triage", "--file", p("pts.csv"), "--key", "setting", "--cols", "regime,width_um,depth_um")
    g = json.loads(pipe("gate", d, "--stage", "triage", "--rule", "regime==conduction (no flag)"))
    check("process: only the conduction-mode settings survive the regime gate", g["kept"] == sum(r["regime"] == "conduction (no flag)" for r in pts) and g["kept"] >= 1)
    pipe("advance", d); check("process: validate needs width_um, which am.py supplied", status(d)["stage"] == "validate" and not status(d)["missing_for_advance"])
    pipe("advance", d); check("process: select follows validate and needs batch_rank", status(d)["stage"] == "select" and "batch_rank" in status(d)["missing_for_advance"])
    run("candidate-selection", "select_batch.py", "pick", p("proc", "candidates.csv"), "--id", "representation", "--where", "status=active", "--max", "width_um", "--k", 2, "--out", p("proc_batch.csv"))
    pipe("record", d, "--stage", "select", "--file", p("proc_batch.csv"), "--key", "representation", "--cols", "batch_rank")
    check("process: the chosen batch is recorded, two settings ranked", sum(1 for r in rcsv(p("proc", "candidates.csv")) if r.get("batch_rank")) == 2)
    g = json.loads(pipe("gate", d, "--stage", "select", "--rule", "batch_rank>=1"))
    check("process: the gate drops every setting that was not chosen, and the two chosen remain", g["kept"] == 2)
    pipe("advance", d); md = pipe("report", d, "--by", "width_um", "--top", 3)
    check("process: report lists the surviving settings and the regime rule", "316L_P" in md and "regime==conduction" in md)
    if HAVE:
        # ---------------- crystal flow: proto -> validate -> relax -> predict -> report
        d = p("xtal"); pipe("init", d, "--name", "binaries", "--target", "gap", "--modality", "crystal")
        wcsv(p("c.csv"), [{"composition": f} for f in ("NaCl", "KCl", "GaAs", "ZnS")]); pipe("add", d, "--file", p("c.csv"), "--col", "composition")
        pipe("advance", d); pipe("advance", d); os.makedirs(p("v")); os.makedirs(p("r"))
        for f, proto, a in (("NaCl", "rocksalt", 5.6), ("KCl", "rocksalt", 6.3), ("GaAs", "zincblende", 5.65), ("ZnS", "zincblende", 5.4)):
            run("crystal-structure-tools", "crystal.py", "proto", proto, *{"NaCl": ("Na", "Cl"), "KCl": ("K", "Cl"), "GaAs": ("Ga", "As"), "ZnS": ("Zn", "S")}[f], "--a", a, "--out", p("v", f + ".cif"))
            open(p("v", f + ".json"), "w").write(run("crystal-structure-tools", "crystal.py", "validate", p("v", f + ".cif")))
        r = json.loads(pipe("collect", d, "--stage", "triage", "--files", *[p("v", f + ".json") for f in ("NaCl", "KCl", "GaAs", "ZnS")], "--fields", "density_g_cm3=density_g_cm3"))
        check("crystal: validate outputs are collected by file name", r["matched"] == 4)
        pipe("gate", d, "--stage", "triage", "--rule", "density_g_cm3>=1"); pipe("advance", d)
        check("crystal: relax stage requires energy_per_atom_eV", "energy_per_atom_eV" in status(d)["missing_for_advance"])
        # EMT does not cover these elements, so use the single-point energy of the unrelaxed cell through the mlip skill's error path
        res = subprocess.run([sys.executable, os.path.join(ROOT, "mlip-relaxation", "scripts", "relax.py"), "energy", p("v", "NaCl.cif"), "--calc", "emt"], capture_output=True, text=True)
        check("crystal: EMT refuses NaCl with a message, so the agent must pick another calculator", res.returncode != 0 and "emt" in res.stderr.lower())
        for f in ("NaCl", "KCl", "GaAs", "ZnS"):
            json.dump({"after": {"energy_per_atom_eV": -3.0}}, open(p("r", f + ".json"), "w"))   # stand-in for a MACE relaxation when mace-torch is absent
        pipe("collect", d, "--stage", "relax", "--files", *[p("r", f + ".json") for f in ("NaCl", "KCl", "GaAs", "ZnS")], "--fields", "energy_per_atom_eV=after.energy_per_atom_eV"); pipe("advance", d)
        # stability stage: phase-stability gives the hull distance from the elements and one competing phase (energies are stand-ins; the plumbing is the point)
        check("crystal: stability follows relax and needs e_above_hull_eV", status(d)["stage"] == "stability" and "e_above_hull_eV" in status(d)["missing_for_advance"])
        wcsv(p("phases.csv"), [{"formula": f, "energy_per_atom_eV": e} for f, e in (("Na", 0), ("K", 0), ("Ga", 0), ("Zn", 0), ("Cl", 0), ("As", 0), ("S", 0), ("NaCl", -1.0), ("KCl", -1.0), ("GaAs", -0.3), ("ZnS", -0.8), ("ZnS2", -1.5))])
        hull = json.loads(run("phase-stability", "stability.py", "hull", p("phases.csv"), "--candidates", "NaCl,KCl,GaAs,ZnS", "--out", p("hull.csv")))
        check("crystal: ZnS sits 0.325 eV/atom above the Zn-ZnS2 tie line, the others are on the hull", abs(next(r for r in hull["results"] if r["formula"] == "ZnS")["e_above_hull_eV"] - 0.325) < 1e-6 and hull["stable_within_tol"] == ["NaCl", "KCl", "GaAs"])
        pipe("record", d, "--stage", "stability", "--file", p("hull.csv"), "--key", "formula", "--cols", "e_above_hull_eV")
        g = json.loads(pipe("gate", d, "--stage", "stability", "--rule", "e_above_hull_eV<=0.5"))
        check("crystal: the hull column the stage requires comes from phase-stability and the gate keeps all four at 0.5 eV", g["kept"] == 4)
        pipe("advance", d)
        run("crystal-property-ml", "matml.py", "predict", p("train.csv"), p("c.csv"), "--target", "gap", "--model", "knn", "--exclude-self", "--out", p("pred.csv"))
        pipe("record", d, "--stage", "predict", "--file", p("pred.csv"), "--key", "composition", "--cols", "pred_value", "--rename", "gap_pred=pred_value")
        check("crystal: predictions from matml enter the table under the pipeline's column name", all(r["pred_value"] for r in rcsv(p("xtal", "candidates.csv"))))
        pipe("advance", d); check("crystal: select stage follows predict", status(d)["stage"] == "select")
        run("candidate-selection", "select_batch.py", "pareto", p("xtal", "candidates.csv"), "--id", "representation", "--where", "status=active", "--max", "pred_value", "--min", "e_above_hull_eV", "--out", p("front.csv"))
        run("candidate-selection", "select_batch.py", "pick", p("front.csv"), "--id", "representation", "--max", "pred_value", "--k", 2, "--out", p("xbatch.csv"))
        pipe("record", d, "--stage", "select", "--file", p("xbatch.csv"), "--key", "representation", "--cols", "batch_rank"); pipe("gate", d, "--stage", "select", "--rule", "batch_rank>=1"); pipe("advance", d)
        check("crystal: report stage reached after a recorded batch", status(d)["stage"] == "report")
        # ---------------- catalyst flow: slab -> adsorption energies -> collect the best site
        d = p("cat"); pipe("init", d, "--name", "CO on metals", "--target", "binding", "--modality", "catalyst")
        wcsv(p("m.csv"), [{"surface": "Cu"}, {"surface": "Pt"}]); pipe("add", d, "--file", p("m.csv"), "--col", "surface"); os.makedirs(p("a"))
        for m in ("Cu", "Pt"):
            run("catalyst-adsorption", "adsorb.py", "slab", m, "--facet", "fcc111", "--size", 2, 2, 3, "--vacuum", 8, "--out", p("a", m + ".cif"))
            open(p("a", m + ".json"), "w").write(run("catalyst-adsorption", "adsorb.py", "energy", p("a", m + ".cif"), "CO", "--calc", "emt", "--out", p("a", "runs_" + m), "--fmax", 0.1))
        pipe("advance", d); pipe("advance", d)
        os.makedirs(p("a", "bulk"))
        for m in ("Cu", "Pt"):   # relax stage: bulk relaxed with the same calculator, collected by file name
            run("crystal-structure-tools", "crystal.py", "proto", "fcc", m, "--a", 3.8, "--out", p("a", m + "_bulk.cif"))
            open(p("a", "bulk", m + ".json"), "w").write(run("mlip-relaxation", "relax.py", "relax", p("a", m + "_bulk.cif"), "--calc", "emt", "--out", p("a", m + "_bulk_relaxed.cif")))
        pipe("collect", d, "--stage", "relax", "--files", p("a", "bulk", "Cu.json"), p("a", "bulk", "Pt.json"), "--fields", "energy_per_atom_eV=after.energy_per_atom_eV")
        pipe("advance", d); check("catalyst: relaxed bulk energies let the project reach adsorb", status(d)["stage"] == "adsorb")
        r = json.loads(pipe("collect", d, "--stage", "adsorb", "--files", p("a", "Cu.json"), p("a", "Pt.json"), "--fields", "e_ads_eV=unique_minima.0.E_ads_eV,best_site=unique_minima.0.final_site"))
        rows = {r["representation"]: r for r in rcsv(p("cat", "candidates.csv"))}
        check("catalyst: best adsorption energy and site are collected from the nested output", r["matched"] == 2 and float(rows["Pt"]["e_ads_eV"]) < 0 and rows["Cu"]["best_site"] in ("top", "bridge", "hollow", "fcc", "hcp"))
        check("catalyst: EMT puts Pt below Cu for CO, as expected for a stronger binder", float(rows["Pt"]["e_ads_eV"]) < float(rows["Cu"]["e_ads_eV"]))
        # screen stage: catalyst-screening reads the collected energies and its distance to the window comes back into the table
        for m in ("Cu", "Pt"):
            open(p("a", m + "_H.json"), "w").write(json.dumps(dict(json.loads(run("catalyst-adsorption", "adsorb.py", "energy", p("a", m + ".cif"), "H", "--calc", "emt", "--out", p("a", "runsH_" + m), "--fmax", 0.1)), surface=m)))
        pipe("collect", d, "--stage", "adsorb", "--files", p("a", "Cu_H.json"), p("a", "Pt_H.json"), "--fields", "e_h_eV=unique_minima.0.E_ads_eV", "--key-from", "surface")
        pipe("advance", d); check("catalyst: screen stage follows adsorb", status(d)["stage"] == "screen" and status(d)["this_stage"]["skills"] == ["catalyst-screening"])
        rows = rcsv(p("cat", "candidates.csv"))
        wcsv(p("scr_in.csv"), [{"material": r["representation"], "facet": "111", "E_CO": r["e_ads_eV"], "E_H": r["e_h_eV"]} for r in rows])
        run("catalyst-screening", "screen.py", "screen", p("scr_in.csv"), "--reaction", "CO2RR", "--out", p("scr.csv"))
        pipe("record", d, "--stage", "screen", "--file", p("scr.csv"), "--key", "material", "--cols", "pass,distance_to_window_eV")
        check("catalyst: screen.py output carries the column the screen stage requires", "distance_to_window_eV" not in status(d)["missing_for_advance"])
        pipe("advance", d); check("catalyst: validate follows screen", status(d)["stage"] == "validate")
    if HAVE_RDKIT:
        # ---------------- polymer flow: repeat units -> descriptors -> prediction -> Tg from an MD cooling scan
        d = p("poly"); pipe("init", d, "--name", "high-Tg polymers", "--target", "Tg above 350 K", "--modality", "polymer")
        wcsv(p("units.csv"), [{"smiles": "*CC(c1ccccc1)*"}, {"smiles": "*CC*"}, {"smiles": "CC"}]); pipe("add", d, "--file", p("units.csv"), "--col", "smiles")
        pipe("advance", d); pipe("advance", d)
        run("polymer-design", "polymer.py", "table", p("units.csv"), "--out", p("units_desc.csv"))
        pipe("record", d, "--stage", "triage", "--file", p("units_desc.csv"), "--key", "smiles", "--cols", "mass_per_unit,valid")
        g = json.loads(pipe("gate", d, "--stage", "triage", "--rule", "valid==1"))
        check("polymer: a unit without two attachment points is dropped at triage", g == {"kept": 2, "dropped": 1})
        pipe("advance", d)
        wcsv(p("ppred.csv"), [{"smiles": "*CC(c1ccccc1)*", "pred_value": "370"}, {"smiles": "*CC*", "pred_value": "200"}])   # stand-in predictions
        pipe("record", d, "--stage", "predict", "--file", p("ppred.csv"), "--key", "smiles"); pipe("gate", d, "--stage", "predict", "--rule", "pred_value>=350"); pipe("advance", d)
        check("polymer: simulate stage runs polymer-md and needs tg_K", status(d)["stage"] == "simulate" and "polymer-md" in status(d)["this_stage"]["skills"] and list(status(d)["missing_for_advance"]) == ["tg_K"])
        open(p("tg.json"), "w").write(json.dumps(dict(json.loads(run("polymer-md", "polymd.py", "tg", os.path.join(DATA, "..", "..", "results", "polymer", "cooling_seed1.csv"))), smiles="*CC(c1ccccc1)*")))
        pipe("collect", d, "--stage", "simulate", "--files", p("tg.json"), "--fields", "tg_K=tg_K", "--key-from", "smiles"); pipe("advance", d)
        check("polymer: Tg from polymd.py fills the simulate stage and the flow reaches select", status(d)["stage"] == "select")
        run("candidate-selection", "select_batch.py", "pick", p("poly", "candidates.csv"), "--id", "representation", "--where", "status=active", "--max", "pred_value", "--k", 1, "--out", p("pbatch.csv"))
        pipe("record", d, "--stage", "select", "--file", p("pbatch.csv"), "--key", "representation", "--cols", "batch_rank"); pipe("gate", d, "--stage", "select", "--rule", "batch_rank>=1"); pipe("advance", d)
        check("polymer: after the batch is chosen the flow reaches report", status(d)["stage"] == "report")
        # ---------------- solvent flow: ionic liquids parsed by ionic-liquid-co2
        d = p("il"); pipe("init", d, "--name", "CO2 ionic liquids", "--target", "x_CO2 at 298 K, 1 bar", "--modality", "solvent")
        ils = ["[Cl-].CCCCn1cc[n+](C)c1", "F[B-](F)(F)F.CCCCn1cc[n+](C)c1"]
        wcsv(p("ils.csv"), [{"smiles": x} for x in ils]); pipe("add", d, "--file", p("ils.csv"), "--col", "smiles"); pipe("advance", d); pipe("advance", d)
        for i, x in enumerate(ils): open(p(f"il{i}.json"), "w").write(json.dumps(dict(json.loads(run("ionic-liquid-co2", "ilco2.py", "parse", x)), smiles=x)))
        pipe("collect", d, "--stage", "triage", "--files", p("il0.json"), p("il1.json"), "--fields", "molar_mass_g_mol=molar_mass_g_mol,neutral=neutral", "--key-from", "smiles")
        check("solvent: parsed molar masses enter the table and triage can be left", not status(d)["missing_for_advance"] and json.loads(pipe("advance", d)) and status(d)["stage"] == "predict")
    # ---------------- membrane flow: pores -> sieving -> Debye length -> permeance -> batch
    d = p("mem"); pipe("init", d, "--name", "desalination pores", "--target", "pass water, block Na+", "--modality", "membrane")
    sizes = [5.0, 6.5, 9.0]; wcsv(p("pores.csv"), [{"setting": f"pore_{x}"} for x in sizes]); pipe("add", d, "--file", p("pores.csv"), "--col", "setting"); pipe("advance", d); pipe("advance", d)
    for x in sizes: open(p(f"sv{x}.json"), "w").write(json.dumps(dict(json.loads(run("membrane-nanopore", "membrane.py", "sieve", "--diameter", x)), setting=f"pore_{x}")))
    pipe("collect", d, "--stage", "sieve", "--files", *[p(f"sv{x}.json") for x in sizes], "--fields", "pore_diameter_A=pore_diameter_A", "--key-from", "setting")
    check("membrane: sieve results are collected by setting and the stage can be left", json.loads(pipe("advance", d)) and status(d)["stage"] == "channel")
    open(p("debye.json"), "w").write(run("ion-nanoconfinement", "ions.py", "debye", "--conc", 0.5))
    pipe("record-all", d, "--stage", "channel", "--from-json", p("debye.json"), "--cols", "debye_length_nm", "--note", "one electrolyte for every pore"); pipe("advance", d)
    check("membrane: validate needs permeance_L_m2_h_bar", status(d)["stage"] == "validate" and "permeance_L_m2_h_bar" in status(d)["missing_for_advance"])
    wcsv(p("cross.csv"), [{"water": 40 + i, "ion": 1 if i % 3 == 0 else 0} for i in range(8)])
    open(p("flux.json"), "w").write(run("membrane-nanopore", "membrane.py", "flux", p("cross.csv"), "--area-nm2", 4.0, "--time-ns", 8.0, "--dp-bar", 100, "--c-feed", 0.5))
    pipe("record-all", d, "--stage", "validate", "--from-json", p("flux.json"), "--cols", "permeance_L_m2_h_bar", "--note", "one MD run, not per pore"); pipe("advance", d)
    check("membrane: select follows validate", status(d)["stage"] == "select" and status(d)["this_stage"]["skills"] == ["candidate-selection"])
    # ---------------- simulator flow: every rung has an entry point
    d = p("sim"); pipe("init", d, "--name", "new water model", "--target", "density and Hvap at 298 K", "--modality", "simulator")
    wcsv(p("models.csv"), [{"model": "single-site CG water, run A"}, {"model": "single-site CG water, run B"}]); pipe("add", d, "--file", p("models.csv"), "--col", "model", "--stage", "inputs")
    seen = []
    for _ in range(5): seen.append(status(d)["stage"]); pipe("advance", d)
    check("simulator: the stages run scope, inputs, functional, forcefield, properties, then report", seen == ["scope", "inputs", "functional", "forcefield", "properties"] and status(d)["stage"] == "report")
    # ---------------- eval and data hand-offs
    wcsv(p("pr.csv"), [{"y": g, "yhat": g + (0.3 if i % 2 else -0.3), "base": 4.0} for i, (f, g) in enumerate(SYN)])
    m = json.loads(run("materials-eval", "mateval.py", "metrics", p("pr.csv"), "--true", "y", "--pred", "yhat", "--train-mean", 4.0))
    check("eval: a model off by 0.3 eV beats the mean baseline", abs(m["model"]["mae"] - 0.3) < 1e-6 and m["skill_vs_baseline"] > 0.8)
    s = json.loads(run("materials-data", "matdata.py", "summary", p("train.csv"), "--target", "gap"))
    check("data: the summary counts the 12 rows and flags nothing alarming", s["usable"] == 12 and s["duplicate_rows"] == 0)
    rl = json.loads(run("materials-literature-rag", "litrag.py", "reading-list", "--topic", "Additive manufacturing"))
    check("rag: the reading list includes AMGPT", any("AMGPT" in x["title"] for x in rl))
print(f"\n{ok} flow checks passed" + ("" if HAVE else " (ase flows skipped)") + ("" if HAVE_RDKIT else " (RDKit flows skipped)"))
