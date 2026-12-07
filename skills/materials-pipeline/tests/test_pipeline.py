"""Run: python tests/test_pipeline.py"""
import csv, json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import pipeline as P

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(fn, *a, **k):
    try: fn(*a, **k); return False
    except ValueError: return True
def wcsv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

check("every flow starts with scope and ends with report", all(n[0] == "scope" and n[-1] == "report" for n in map(P.names, P.FLOWS)))
check("there are nine flows", sorted(P.FLOWS) == ["alloy", "catalyst", "crystal", "framework", "membrane", "polymer", "process", "simulator", "solvent"])
check("every flow stage points at skills that exist", all(os.path.isdir(os.path.join(os.path.dirname(__file__), "..", "..", sk)) for m in P.FLOWS for _, sks, _, _ in P.FLOWS[m] for sk in sks))
check("required columns are names the skills actually emit", {c for m in P.FLOWS for _, _, req, _ in P.FLOWS[m] for c in req} <= {"density_g_cm3", "energy_per_atom_eV", "pred_value", "vec", "delta_pct", "regime", "width_um", "e_ads_eV", "e_ads_dft_eV", "lcd_A", "distance_to_window_eV", "mass_per_unit", "tg_K", "molar_mass_g_mol", "e_above_hull_eV", "batch_rank", "pore_diameter_A", "debye_length_nm", "permeance_L_m2_h_bar"})
SKILLS = os.path.join(os.path.dirname(__file__), "..", "..")
check("every trust-ladder rung points at skills that exist", all(os.path.isdir(os.path.join(SKILLS, sk)) for _, sks, _ in P.CHECKS for sk in sks))
check("every skill in the suite has a place in a flow or on the trust ladder", {d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d))} - {"materials-pipeline"} <= {sk for m in P.FLOWS.values() for _, sks, _, _ in m for sk in sks} | {sk for _, sks, _ in P.CHECKS for sk in sks})
check("catalyst flow screens against reaction windows after adsorption", P.names("catalyst").index("screen") == P.names("catalyst").index("adsorb") + 1)

with tempfile.TemporaryDirectory() as t:
    d, p = os.path.join(t, "proj"), lambda n: os.path.join(t, n)
    check("bad modality rejected", raises(P.init, d, "x", "y", "protein"))
    P.init(d, "Hard stable HEA", "bcc refractory alloy", "alloy")
    check("re-init refused", raises(P.init, d, "x", "y", "alloy"))
    wcsv(p("c.csv"), [{"composition": "CoCrFeMnNi", "src": "grid"}, {"composition": "Co Cr Fe Mn Ni", "src": "grid"}, {"composition": "AlCoCrFeNi", "src": "grid"}, {"composition": "NbMoTaW", "src": "grid"}, {"composition": "", "src": "x"}])
    r = P.add(d, p("c.csv"), "composition", "grid enumeration")
    check("add dedupes (whitespace-insensitive) and skips empties", r == {"added": 3, "duplicates_skipped": 1, "empty_skipped": 1, "total": 3})
    check("add refuses a missing column", raises(P.add, d, p("c.csv"), "nope"))
    s = P.status(d)
    check("status: stage, counts, this/next skills", s["stage"] == "scope" and s["active"] == 3 and "materials-literature-rag" in s["this_stage"]["skills"] and s["next_stage"]["stage"] == "generate")
    for _ in range(2): P.advance(d)                                       # scope -> generate -> triage
    check("reached triage", P.status(d)["stage"] == "triage")
    check("cannot leave triage without vec and delta_pct", raises(P.advance, d) and set(P.status(d)["missing_for_advance"]) == {"vec", "delta_pct"})
    wcsv(p("props.csv"), [{"composition": "CoCrFeMnNi", "vec": "8.0", "delta_pct": "1.1"}, {"composition": "AlCoCrFeNi", "vec": "7.2", "delta_pct": "5.9"}, {"composition": "NbMoTaW", "vec": "5.5", "delta_pct": "2.3"}, {"composition": "ZZ", "vec": "1", "delta_pct": "1"}])
    r = P.record(d, "triage", p("props.csv"), "composition", ["vec", "delta_pct"])
    check("record merges by representation and counts unmatched", r["matched"] == 3 and r["unmatched"] == 1)
    check("record rejects unknown requested columns", raises(P.record, d, "triage", p("props.csv"), "composition", ["nonexistent"]))
    g = P.gate(d, "triage", ["vec>=6.87", "delta_pct<=6.6"])
    check("gate drops failing candidates", g == {"kept": 2, "dropped": 1})
    _, rows = P.load(d); by = {r["representation"]: r for r in rows}
    check("drop reasons are recorded", by["NbMoTaW"]["status"] == "dropped" and "vec=5.5" in by["NbMoTaW"]["drop_reason"] and by["NbMoTaW"]["dropped_at"] == "triage")
    check("gate on a missing column drops with 'missing'", P.gate(d, "triage", ["hardness_hv>=300"]) == {"kept": 0, "dropped": 2})
    check("advance refused with no active candidates", raises(P.advance, d))
    check("bad rule rejected", raises(P.gate, d, "triage", ["vec ~ 3"]))
    check("unknown stage rejected", raises(P.gate, d, "nonsense", ["vec>1"]))

    # a second project, run through to the end
    d2 = os.path.join(t, "p2"); P.init(d2, "Run 2", "target", "crystal")
    wcsv(p("x.csv"), [{"formula": "NaCl"}, {"formula": "KBr"}, {"formula": "XYZ"}])
    P.add(d2, p("x.csv"), "formula")
    for _ in range(2): P.advance(d2)
    wcsv(p("q.csv"), [{"formula": "NaCl", "density_g_cm3": "2.16"}, {"formula": "KBr", "density_g_cm3": "2.75"}, {"formula": "XYZ", "density_g_cm3": "0.1"}]); P.record(d2, "triage", p("q.csv"), "formula"); P.gate(d2, "triage", ["density_g_cm3>=1"]); P.advance(d2)
    check("now at relax with 2 active", (lambda s: s["stage"] == "relax" and s["active"] == 2)(P.status(d2)))
    wcsv(p("rx.csv"), [{"id": "C0001", "energy_per_atom_eV": "-3.40"}, {"id": "C0002", "energy_per_atom_eV": "-3.1"}]); P.record(d2, "relax", p("rx.csv"), "id"); P.advance(d2)
    check("at stability, needs e_above_hull_eV", P.status(d2)["stage"] == "stability" and "e_above_hull_eV" in P.status(d2)["missing_for_advance"])
    wcsv(p("hl.csv"), [{"id": "C0001", "e_above_hull_eV": "0.0"}, {"id": "C0002", "e_above_hull_eV": "0.2"}]); P.record(d2, "stability", p("hl.csv"), "id"); P.advance(d2)
    check("at predict, needs pred_value", P.status(d2)["stage"] == "predict" and "pred_value" in P.status(d2)["missing_for_advance"])
    wcsv(p("pr.csv"), [{"id": "C0001", "pred_value": "7.4"}, {"id": "C0002", "pred_value": "6.9"}]); P.record(d2, "predict", p("pr.csv"), "id"); P.advance(d2)
    check("at select, needs batch_rank", P.status(d2)["stage"] == "select" and "batch_rank" in P.status(d2)["missing_for_advance"])
    wcsv(p("sl.csv"), [{"id": "C0001", "batch_rank": "1"}, {"id": "C0002", "batch_rank": "2"}]); P.record(d2, "select", p("sl.csv"), "id"); P.advance(d2)
    check("final stage reached; further advance refused", P.status(d2)["stage"] == "report" and raises(P.advance, d2))
    md = P.report(d2, 5, "pred_value")
    check("report has funnel, top table, provenance, caveats", all(x in md for x in ("## Funnel", "## Top 2 active candidates (by pred_value)", "NaCl", "7.4", "## Provenance", "## Caveats", "density_g_cm3>=1")))
    check("report lists drop reasons", "density_g_cm3=0.1 fails density_g_cm3>=1" in md)
    check("report orders by ascending value for energies", P.report(d2, 5, "energy_per_atom_eV").index("C0001") < P.report(d2, 5, "energy_per_atom_eV").index("C0002"))
    led = [json.loads(l) for l in open(os.path.join(d2, "ledger.jsonl"))]
    check("ledger recorded every step in order", [e["event"] for e in led][:3] == ["init", "add", "advance"] and sum(e["event"] == "advance" for e in led) == 7)

    check("process flow has no ML stage and catalyst flow has an adsorb stage", "predict" not in P.names("process") and "adsorb" in P.names("catalyst"))
    # project-level measurement applied to every active candidate, and noted in the ledger
    d4 = p("proj4"); P.init(d4, "x", "y", "framework"); wcsv(p("h4.csv"), [{"cif": "a"}, {"cif": "b"}]); P.add(d4, p("h4.csv"), "cif")
    json.dump({"energy_per_atom_eV": -5.1, "fmax": 0.02, "steps": 40}, open(p("m.json"), "w"))
    r = P.record_all(d4, "validate", p("m.json"), ["energy_per_atom_eV", "fmax"], "same calculator for every framework")
    _, rows4 = P.load(d4)
    check("record-all copies the chosen columns to every active candidate", r["candidates"] == 2 and all(q["energy_per_atom_eV"] == "-5.1" and "steps" not in q for q in rows4))
    check("record-all says in the ledger that the value is project-level", "same calculator" in open(os.path.join(d4, "ledger.jsonl")).read())
    check("record-all refuses a JSON file that is not an object", raises(lambda: (json.dump([1], open(p("bad.json"), "w")), P.record_all(d4, "validate", p("bad.json")))))
    # collect: one JSON per candidate, dotted paths, key from the file name or a field
    d5 = p("proj5"); P.init(d5, "c", "t", "crystal"); wcsv(p("f5.csv"), [{"formula": "NaCl"}, {"formula": "MgO"}]); P.add(d5, p("f5.csv"), "formula")
    os.makedirs(p("js")); json.dump({"after": {"energy_per_atom_eV": -3.3}, "density_g_cm3": 2.1}, open(p("js/NaCl.json"), "w")); json.dump({"after": {"energy_per_atom_eV": -5.0}, "density_g_cm3": 3.6}, open(p("js/MgO.json"), "w"))
    r = P.collect(d5, "relax", [p("js/NaCl.json"), p("js/MgO.json")], {"energy_per_atom_eV": "after.energy_per_atom_eV", "density_g_cm3": "density_g_cm3"})
    _, rows5 = P.load(d5); by5 = {q["representation"]: q for q in rows5}
    check("collect fills columns from nested JSON by file name", r["matched"] == 2 and by5["MgO"]["energy_per_atom_eV"] == "-5.0" and by5["NaCl"]["density_g_cm3"] == "2.1")
    check("collect logs itself", "collect" in open(os.path.join(d5, "ledger.jsonl")).read())
    check("collect refuses a missing path", raises(P.collect, d5, "relax", [p("js/NaCl.json")], {"x": "after.nope"}))
    json.dump({"formula": "NaCl", "v": 1}, open(p("js/anon.json"), "w"))
    check("collect can take the key from a field", P.collect(d5, "relax", [p("js/anon.json")], {"v": "v"}, "formula")["matched"] == 1)
print(f"\n{ok} checks passed")
