#!/usr/bin/env python3
"""Materials project tracker: one candidates table, one ledger, stage gates, a funnel and a report (stdlib only).

  stages   python pipeline.py stages [crystal|alloy|process|catalyst|framework|membrane|polymer|solvent|simulator]   the flow and which skill runs each stage
  checks   python pipeline.py checks                                        the trust ladder: which skill checks each layer under the numbers
  init     python pipeline.py init DIR --name NAME --target "TARGET" --modality crystal
  add      python pipeline.py add DIR --file cands.csv --col formula [--source "prototype enumeration"] [--stage generate]
  record   python pipeline.py record DIR --stage triage --file results.csv --key formula [--cols density_g_cm3,vec] [--rename file=id]
  record-all python pipeline.py record-all DIR --stage relax --from-json summary.json [--cols energy_per_atom_eV] --note "same settings for every candidate"
           copy a project-level measurement (one JSON object) onto every active candidate; the ledger notes that it is not per-candidate
  collect  python pipeline.py collect DIR --stage triage --files out/*.json --fields density_g_cm3=density_g_cm3,energy_per_atom_eV=after.energy_per_atom_eV [--key-from filename|FIELD]
           gather one JSON object per candidate (the skills' own output) into the table; the file name, or a field, is the candidate's formula or id
  gate     python pipeline.py gate DIR --stage triage --rule "vec>=8" --rule "delta_pct<=6.6"
  status   python pipeline.py status DIR                                        funnel, current stage, what is missing, next skill
  advance  python pipeline.py advance DIR                                       move to the next stage if requirements are met
  report   python pipeline.py report DIR [--top 10 --by pred_value] [--out report.md]

Every command appends to ledger.jsonl, so the path from first idea to final shortlist can be reconstructed and audited.
Candidates are identified by their formula, composition string or structure id; metric columns are whatever the skills produce (density_g_cm3, vec, e_ads_eV, ...).
"""
import argparse, csv, hashlib, json, operator, os, re, sys, time

FLOWS = {
    "crystal": [
        ("scope", ["materials-literature-rag", "materials-data"], [], "State the property, the target value and the chemical space. Pull the known compounds and benchmark data."),
        ("generate", ["crystal-structure-tools", "alloy-design"], [], "Enumerate prototypes and substitutions, or import structures from your generator or a database."),
        ("triage", ["crystal-structure-tools", "materials-eval"], ["density_g_cm3"], "Parse, check overlaps, charge balance and symmetry. Score the generator for validity, uniqueness and novelty."),
        ("relax", ["mlip-relaxation", "simulation-input-lint"], ["energy_per_atom_eV"], "Relax with a universal potential, fit an equation of state, and lint the DFT inputs for the survivors."),
        ("stability", ["phase-stability"], ["e_above_hull_eV"], "Compute the energy above the convex hull against the competing phases, all from the same calculator, and drop candidates above your tolerance."),
        ("predict", ["crystal-property-ml", "crystal-augmentation", "crystal-text", "materials-eval"], ["pred_value"], "Predict the target property on a split that matches the deployment, with a baseline and a paired comparison. Augmented copies and text descriptions stay on their parent's side of the split."),
        ("select", ["candidate-selection"], ["batch_rank"], "Rank the survivors on the property and the hull distance together and choose the next batch to compute with DFT or make, with a diversity filter."),
        ("report", ["materials-literature-rag"], [], "Write the shortlist with provenance, caveats and the DFT or experiments that would confirm it."),
    ],
    "alloy": [
        ("scope", ["materials-literature-rag", "materials-data"], [], "State the application, the property window and the element palette."),
        ("generate", ["alloy-design"], [], "Enumerate compositions on a grid, with element bounds and a step."),
        ("triage", ["alloy-design"], ["vec", "delta_pct"], "Screen with the valence-electron-concentration, size-mismatch and entropy rules (necessary conditions only)."),
        ("predict", ["crystal-property-ml", "materials-eval"], ["pred_value"], "Predict the property with a model trained on a chemical-system split; compare to the baseline."),
        ("process", ["additive-manufacturing"], ["regime"], "Check that the alloy can be printed or cast in a defect-free window."),
        ("select", ["candidate-selection"], ["batch_rank"], "Rank the printable alloys on the property and choose the next batch to make."),
        ("report", ["materials-literature-rag"], [], "Write the shortlist with provenance and caveats."),
    ],
    "process": [
        ("scope", ["materials-literature-rag"], [], "State the material, the machine and the quality target."),
        ("generate", ["additive-manufacturing"], [], "Lay out the power-speed grid or the candidate parameter sets."),
        ("triage", ["additive-manufacturing"], ["regime"], "Classify each setting as conduction, keyhole, lack of fusion or acceptable."),
        ("validate", ["additive-manufacturing", "simulation-input-lint"], ["width_um"], "Compute melt-pool size and lint the G-code."),
        ("select", ["candidate-selection"], ["batch_rank"], "Choose the settings for the trial prints: spread across the window, not clustered at one corner."),
        ("report", ["materials-literature-rag"], [], "Write the window and the print plan with caveats."),
    ],
    "catalyst": [
        ("scope", ["materials-literature-rag", "catalyst-screening"], [], "State the reaction, its descriptor windows and the metal palette."),
        ("generate", ["catalyst-adsorption", "crystal-structure-tools"], [], "Build the surfaces and list adsorption sites."),
        ("relax", ["mlip-relaxation", "phase-stability", "simulation-input-lint"], ["energy_per_atom_eV"], "Relax the bulk, check lattice constants against experiment, and compute the formation energy that some reactions' windows require."),
        ("adsorb", ["catalyst-adsorption", "adsorption-energy-ml"], ["e_ads_eV"], "Compute adsorption energies at every site and classify the final geometry, or predict them with a model checked on an out-of-distribution split."),
        ("screen", ["catalyst-screening"], ["distance_to_window_eV"], "Apply the reaction's descriptor windows per facet; nudge near misses with strain or dopants and log every trial."),
        ("validate", ["simulation-input-lint", "materials-eval"], ["e_ads_dft_eV"], "Re-compute the best sites with DFT, using linted inputs, and compare to the potential."),
        ("select", ["candidate-selection"], ["batch_rank"], "Choose which surfaces and sites to re-compute with DFT first, from the distance to the window and the model's uncertainty."),
        ("report", ["materials-literature-rag"], [], "Write the ranking with provenance and caveats."),
    ],
    "framework": [
        ("scope", ["materials-literature-rag", "materials-data"], [], "State the guest molecule and the separation or storage target."),
        ("generate", ["mof-design", "crystal-structure-tools"], [], "Collect or generate frameworks; prepare CIFs."),
        ("triage", ["crystal-structure-tools", "materials-eval"], ["density_g_cm3"], "Check structural validity, uniqueness and novelty."),
        ("pores", ["mof-design"], ["lcd_A"], "Compute void fraction, largest cavity and pore-limiting diameter, and compare them to the guest's size."),
        ("validate", ["simulation-input-lint", "mlip-relaxation"], ["energy_per_atom_eV"], "Relax the survivors and lint the inputs for adsorption or transport simulations."),
        ("select", ["candidate-selection"], ["batch_rank"], "Choose the frameworks to simulate for adsorption first: the best on the target and different from each other."),
        ("report", ["materials-literature-rag"], [], "Write the shortlist with provenance and caveats."),
    ],
    "membrane": [
        ("scope", ["materials-literature-rag"], [], "State what must pass and what must be blocked, their hydrated sizes, the pressure and the salt concentration."),
        ("generate", ["membrane-nanopore"], [], "Build pores of a range of sizes in the 2D sheet."),
        ("sieve", ["membrane-nanopore"], ["pore_diameter_A"], "Test which water and hydrated ions each pore passes by size, and keep the ones that separate the target."),
        ("channel", ["ion-nanoconfinement"], ["debye_length_nm"], "For ions in a charged pore, compare the Debye length with the pore width and check the Poisson-Boltzmann profile."),
        ("validate", ["membrane-nanopore", "simulation-input-lint"], ["permeance_L_m2_h_bar"], "Lint the MD inputs, then turn crossing counts into permeance and rejection with block error."),
        ("select", ["candidate-selection"], ["batch_rank"], "Choose the pore sizes to simulate or fabricate: the best trade-off of permeance and rejection, not all at one size."),
        ("report", ["materials-literature-rag"], [], "Write the pore window and the simulation plan with caveats."),
    ],
    "polymer": [
        ("scope", ["materials-literature-rag", "polymer-property-ml"], [], "State the property and target; pick the matching TransPolymer benchmark or your own data."),
        ("generate", ["polymer-design"], [], "List candidate repeat units with two '*' attachment points."),
        ("triage", ["polymer-design"], ["mass_per_unit"], "Validate each repeat unit and compute descriptors; invalid units are dropped."),
        ("predict", ["polymer-property-ml", "materials-eval"], ["pred_value"], "Predict the property on a polymer-grouped split, with a fingerprint baseline and a leakage audit."),
        ("simulate", ["polymer-md", "mlff-md-stability"], ["tg_K"], "Build the cell, run MD, gate convergence, extract Tg and density and grade them against references. A machine-learned force field must pass the stability checks first."),
        ("select", ["candidate-selection"], ["batch_rank"], "Choose the polymers to synthesise or simulate longer, using the prediction and its uncertainty."),
        ("report", ["materials-literature-rag"], [], "Write the shortlist with provenance and caveats."),
    ],
    "solvent": [
        ("scope", ["materials-literature-rag"], [], "State the gas, the temperature and pressure range and the solubility unit."),
        ("generate", ["ionic-liquid-co2"], [], "List cation-anion pairs as dot-separated SMILES."),
        ("triage", ["ionic-liquid-co2"], ["molar_mass_g_mol"], "Parse each pair into cation and anion and check charge neutrality."),
        ("predict", ["ionic-liquid-co2", "materials-eval"], ["pred_value"], "Predict solubility on an ion-grouped split against a fingerprint baseline; read fragment effects as hypotheses."),
        ("select", ["candidate-selection"], ["batch_rank"], "Choose the ionic liquids to measure next, covering different cations and anions."),
        ("report", ["materials-literature-rag"], [], "Write the shortlist with provenance and caveats."),
    ],
    "simulator": [
        ("scope", ["materials-literature-rag"], [], "State the quantity the simulator must reproduce, the reference data and the accuracy you need."),
        ("inputs", ["simulation-input-lint"], [], "Lint the DFT, MD and G-code inputs against the task before anything runs."),
        ("functional", ["xc-functional-check"], [], "For a DFT functional: test it against the exact constraints, then against its baseline on every held-out split."),
        ("forcefield", ["mlff-md-stability", "mlip-relaxation"], [], "Name the potential. A machine-learned force field must stay stable in MD, not only match forces."),
        ("properties", ["water-model-validation", "thermal-transport-md", "phase-field"], [], "Grade each simulated property against experiment or theory, with the units and finite-size corrections right."),
        ("report", ["materials-literature-rag"], [], "State which rungs of the trust ladder were checked, and list the ones that were not as caveats."),
    ],
}
# The flows find candidates. The ladder checks the tools those candidates were scored with, from the inputs up to the models.
CHECKS = [
    ("inputs", ["simulation-input-lint"], "Are the DFT, MD and G-code inputs consistent with the task before anything runs?"),
    ("functional", ["xc-functional-check"], "Does the exchange-correlation functional obey the exact constraints, and does it beat its baseline on every benchmark split?"),
    ("force field", ["mlff-md-stability", "mlip-relaxation"], "Is the potential named, and does a machine-learned one stay stable in MD, not only accurate on forces?"),
    ("simulated properties", ["water-model-validation", "thermal-transport-md", "ion-nanoconfinement", "polymer-md", "phase-field"], "Do MD and continuum results match experiment or theory, with units and finite-size corrections right?"),
    ("data", ["materials-data", "crystal-augmentation"], "Are there duplicate labels, and do augmented copies stay with their parent?"),
    ("models", ["materials-eval", "crystal-property-ml", "crystal-text", "adsorption-energy-ml", "polymer-property-ml", "ionic-liquid-co2"], "Is the split grouped the way the model will be used, is there a baseline, and does the gain survive a paired test?"),
]
OPS = {">=": operator.ge, "<=": operator.le, "==": operator.eq, "!=": operator.ne, ">": operator.gt, "<": operator.lt}
FIXED = ["id", "modality", "representation", "source", "status", "dropped_at", "drop_reason"]


def flow(modality): return FLOWS[modality]
def names(modality): return [s[0] for s in flow(modality)]


def load(d):
    pj = os.path.join(d, "project.json")
    if not os.path.exists(pj): raise ValueError(f"{d} is not a project (run init first)")
    proj = json.load(open(pj))
    rows = list(csv.DictReader(open(os.path.join(d, "candidates.csv")))) if os.path.exists(os.path.join(d, "candidates.csv")) else []
    return proj, rows


def save(d, proj, rows):
    json.dump(proj, open(os.path.join(d, "project.json"), "w"), indent=1)
    cols = FIXED + sorted({k for r in rows for k in r} - set(FIXED))
    with open(os.path.join(d, "candidates.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows: w.writerow({c: r.get(c, "") for c in cols})


def log(d, **rec):
    with open(os.path.join(d, "ledger.jsonl"), "a") as f: f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S"), **rec}) + "\n")


def norm(rep, modality):
    rep = rep.strip()
    return re.sub(r"\s", "", rep)


def init(d, name, target, modality):
    if modality not in FLOWS: raise ValueError(f"modality must be one of {sorted(FLOWS)}")
    os.makedirs(d, exist_ok=True)
    if os.path.exists(os.path.join(d, "project.json")): raise ValueError(f"{d} already holds a project")
    proj = {"name": name, "target": target, "modality": modality, "stage": "scope", "created": time.strftime("%Y-%m-%d")}
    save(d, proj, []); log(d, event="init", name=name, target=target, modality=modality)
    return proj


def add(d, path, col, source="", stage="generate"):
    proj, rows = load(d)
    if stage not in names(proj["modality"]): raise ValueError(f"unknown stage '{stage}'")
    have = {r["representation"] for r in rows}; added = dup = bad = 0
    for r in csv.DictReader(open(path)):
        if col not in r: raise ValueError(f"column '{col}' not in {path}")
        rep = norm(r[col], proj["modality"])
        if not rep: bad += 1; continue
        if rep in have: dup += 1; continue
        have.add(rep); added += 1
        extra = {k: v for k, v in r.items() if k != col and v != ""}
        rows.append({"id": f"C{len(rows) + 1:04d}", "modality": proj["modality"], "representation": rep, "source": source or os.path.basename(path), "status": "active", "dropped_at": "", "drop_reason": "", **extra})
    save(d, proj, rows); log(d, event="add", stage=stage, file=os.path.basename(path), added=added, duplicates=dup, empty=bad, source=source)
    return {"added": added, "duplicates_skipped": dup, "empty_skipped": bad, "total": len(rows)}


def record(d, stage, path, key, cols=None, rename=None):
    rename = rename or {}; key = rename.get(key, key)   # --key may name the column before or after renaming
    proj, rows = load(d)
    if stage not in names(proj["modality"]): raise ValueError(f"unknown stage '{stage}'")
    by = {r["representation"]: r for r in rows}; by_id = {r["id"]: r for r in rows}
    n = unmatched = 0; seen_cols = set()
    for r in csv.DictReader(open(path)):
        r = {rename.get(c, c): v for c, v in r.items()}
        if key not in r: raise ValueError(f"key column '{key}' not in {path}")
        k = r[key].strip(); tgt = by_id.get(k) or by.get(norm(k, proj["modality"]))
        if tgt is None: unmatched += 1; continue
        for c, v in r.items():
            if c == key or (cols and c not in cols) or v == "": continue
            tgt[c] = v; seen_cols.add(c)
        n += 1
    if cols and set(cols) - seen_cols: raise ValueError(f"requested columns not found with values: {sorted(set(cols) - seen_cols)}")
    save(d, proj, rows); log(d, event="record", stage=stage, file=os.path.basename(path), matched=n, unmatched=unmatched, columns=sorted(seen_cols))
    return {"matched": n, "unmatched": unmatched, "columns": sorted(seen_cols)}


def dig(obj, path):
    for part in path.split("."):
        if isinstance(obj, list): obj = obj[int(part)]
        elif isinstance(obj, dict) and part in obj: obj = obj[part]
        else: raise KeyError(path)
    return obj


def collect(d, stage, files, fields, key_from="filename"):
    """Gather per-candidate JSON outputs of the skills (one object per file) into the table. fields maps column -> dotted path."""
    import tempfile
    if not files: raise ValueError("no files given")
    rows = []
    for f in files:
        obj = json.load(open(f))
        if not isinstance(obj, dict): raise ValueError(f"{f} must hold one JSON object")
        key = os.path.splitext(os.path.basename(f))[0] if key_from == "filename" else str(dig(obj, key_from))
        try: rows.append({"key": key, **{c: dig(obj, path) for c, path in fields.items()}})
        except (KeyError, IndexError, ValueError): raise ValueError(f"{f}: one of the paths {sorted(fields.values())} is not in the file")
    tmp = os.path.join(tempfile.mkdtemp(), "collected.csv")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key"] + list(fields)); w.writeheader(); w.writerows(rows)
    r = record(d, stage, tmp, "key", list(fields))
    log(d, event="collect", stage=stage, files=len(files), fields=fields)
    return r


def record_all(d, stage, path, cols=None, note=""):
    proj, rows = load(d)
    if stage not in names(proj["modality"]): raise ValueError(f"unknown stage '{stage}'")
    vals = json.load(open(path))
    if not isinstance(vals, dict): raise ValueError(f"{path} must hold one JSON object of column: value")
    vals = {c: v for c, v in vals.items() if (not cols or c in cols) and isinstance(v, (int, float, str))}
    if not vals: raise ValueError("no usable columns in the JSON file")
    act = [r for r in rows if r["status"] == "active"]
    for r in act: r.update({c: str(v) for c, v in vals.items()})
    save(d, proj, rows); log(d, event="record_all", stage=stage, file=os.path.basename(path), candidates=len(act), columns=sorted(vals), note=note or "project-level value, identical for every candidate")
    return {"candidates": len(act), "columns": sorted(vals), "note": note or "project-level value, identical for every candidate"}


def parse_rule(rule):
    m = re.fullmatch(r"\s*([A-Za-z_][\w]*)\s*(>=|<=|==|!=|>|<)\s*(.+?)\s*", rule)
    if not m: raise ValueError(f"bad rule '{rule}' (use e.g. qed>=0.5)")
    return m.group(1), m.group(2), m.group(3)


def test(row, col, op, val):
    if row.get(col, "") == "": return False, f"{col} missing"
    try: ok = OPS[op](float(row[col]), float(val))
    except ValueError: ok = OPS[op](row[col].strip().lower(), val.strip().lower()) if op in ("==", "!=") else None
    if ok is None: raise ValueError(f"cannot compare non-numeric '{row[col]}' with '{op}'")
    return ok, "" if ok else f"{col}={row[col]} fails {col}{op}{val}"


def gate(d, stage, rules):
    proj, rows = load(d)
    if stage not in names(proj["modality"]): raise ValueError(f"unknown stage '{stage}'")
    parsed = [parse_rule(r) for r in rules]
    kept = dropped = 0
    for r in rows:
        if r["status"] != "active": continue
        why = [w for c, op, v in parsed for ok, w in [test(r, c, op, v)] if not ok]
        if why: r["status"], r["dropped_at"], r["drop_reason"] = "dropped", stage, "; ".join(why); dropped += 1
        else: kept += 1
    proj.setdefault("gates", {}).setdefault(stage, []).extend(rules)
    save(d, proj, rows); log(d, event="gate", stage=stage, rules=rules, kept=kept, dropped=dropped)
    return {"kept": kept, "dropped": dropped}


def missing(proj, rows):
    """Columns required to leave the current stage that some active candidate lacks."""
    req = dict((s[0], s[2]) for s in flow(proj["modality"]))[proj["stage"]]
    act = [r for r in rows if r["status"] == "active"]
    return {c: [r["id"] for r in act if r.get(c, "") == ""] for c in req if any(r.get(c, "") == "" for r in act)}


def status(d):
    proj, rows = load(d); fl = flow(proj["modality"]); order = names(proj["modality"]); i = order.index(proj["stage"])
    act = [r for r in rows if r["status"] == "active"]
    funnel = [{"stage": s, "dropped": sum(r["dropped_at"] == s for r in rows)} for s in order]
    miss = missing(proj, rows)
    nxt = fl[i + 1] if i + 1 < len(fl) else None
    return {"project": proj["name"], "target": proj["target"], "modality": proj["modality"], "stage": proj["stage"], "candidates": len(rows), "active": len(act),
            "dropped_by_stage": {f["stage"]: f["dropped"] for f in funnel if f["dropped"]}, "missing_for_advance": {c: v[:5] for c, v in miss.items()},
            "this_stage": {"skills": fl[i][1], "task": fl[i][3]}, "next_stage": ({"stage": nxt[0], "skills": nxt[1], "task": nxt[3]} if nxt else None)}


def advance(d):
    proj, rows = load(d); order = names(proj["modality"]); i = order.index(proj["stage"])
    if i + 1 >= len(order): raise ValueError("already at the final stage")
    if proj["stage"] not in ("scope", "target", "report") and not any(r["status"] == "active" for r in rows): raise ValueError("no active candidates; add candidates or relax the gates")
    m = missing(proj, rows)
    if m: raise ValueError("cannot leave '%s': columns missing for %s" % (proj["stage"], "; ".join(f"{c} ({len(v)} candidates, e.g. {', '.join(v[:3])})" for c, v in m.items())))
    old = proj["stage"]; proj["stage"] = order[i + 1]; save(d, proj, rows); log(d, event="advance", **{"from": old, "to": proj["stage"]})
    return {"from": old, "to": proj["stage"], "skills": flow(proj["modality"])[i + 1][1]}


def report(d, top=10, by=None):
    proj, rows = load(d); act = [r for r in rows if r["status"] == "active"]
    ledger = [json.loads(l) for l in open(os.path.join(d, "ledger.jsonl"))]
    def key(r):
        try: return float(r[by])
        except (KeyError, ValueError): return float("inf")
    if by:
        desc = by in ("score", "pred_score")
        act = sorted(act, key=lambda r: -key(r) if desc and key(r) != float("inf") else key(r))
    metric_cols = sorted({k for r in rows for k, v in r.items() if k not in FIXED and v != ""})
    L = [f"# {proj['name']}", "", f"- Target: {proj['target']}", f"- Modality: {proj['modality']}", f"- Stage reached: **{proj['stage']}**", f"- Candidates: {len(rows)} total, {len(act)} active", ""]
    L += ["## Funnel", "", "| Stage | Dropped here | Gate rules |", "|---|---|---|"]
    for s in names(proj["modality"]):
        L.append(f"| {s} | {sum(r['dropped_at'] == s for r in rows)} | {'; '.join(proj.get('gates', {}).get(s, [])) or '-'} |")
    cols = ["id", "representation"] + [c for c in metric_cols][:6]
    L += ["", f"## Top {min(top, len(act))} active candidates" + (f" (by {by})" if by else ""), "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in act[:top]: L.append("| " + " | ".join((r.get(c, "") or "")[:60] for c in cols) + " |")
    dr = [r for r in rows if r["status"] == "dropped"]
    if dr:
        L += ["", "## Why candidates were dropped (first 10)", ""] + [f"- {r['id']} at {r['dropped_at']}: {r['drop_reason']}" for r in dr[:10]]
    L += ["", "## Provenance (ledger)", ""] + [f"- {e['t']} {e['event']}" + "".join(f" {k}={v}" for k, v in e.items() if k not in ("t", "event")) for e in ledger]
    L += ["", "## Caveats", "", "- Screening rules, machine-learned predictions and universal-potential energies are filters, not evidence; confirm top candidates with DFT and experiment.", "- Numbers come from the scripts of each skill; see the ledger for files and settings."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stages"); s.add_argument("modality", nargs="?", choices=sorted(FLOWS))
    sub.add_parser("checks")
    s = sub.add_parser("init"); s.add_argument("dir"); s.add_argument("--name", required=True); s.add_argument("--target", required=True); s.add_argument("--modality", required=True)
    s = sub.add_parser("add"); s.add_argument("dir"); s.add_argument("--file", required=True); s.add_argument("--col", required=True); s.add_argument("--source", default=""); s.add_argument("--stage", default="generate")
    s = sub.add_parser("record"); s.add_argument("dir"); s.add_argument("--stage", required=True); s.add_argument("--file", required=True); s.add_argument("--key", required=True); s.add_argument("--cols"); s.add_argument("--rename", help="old=new,old2=new2 : rename columns on the way in")
    s = sub.add_parser("record-all"); s.add_argument("dir"); s.add_argument("--stage", required=True); s.add_argument("--from-json", required=True); s.add_argument("--cols"); s.add_argument("--note", default="")
    s = sub.add_parser("collect"); s.add_argument("dir"); s.add_argument("--stage", required=True); s.add_argument("--files", nargs="+", required=True); s.add_argument("--fields", required=True, help="column=dotted.path,..."); s.add_argument("--key-from", default="filename")
    s = sub.add_parser("gate"); s.add_argument("dir"); s.add_argument("--stage", required=True); s.add_argument("--rule", action="append", required=True)
    s = sub.add_parser("status"); s.add_argument("dir")
    s = sub.add_parser("advance"); s.add_argument("dir")
    s = sub.add_parser("report"); s.add_argument("dir"); s.add_argument("--top", type=int, default=10); s.add_argument("--by"); s.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "stages":
        for m in ([a.modality] if a.modality else FLOWS):
            print(f"\n{m}:"); [print(f"  {i}. {s[0]:9s} -> {', '.join(s[1])}\n       {s[3]}") for i, s in enumerate(FLOWS[m], 1)]
    elif a.cmd == "checks":
        print("Trust ladder, from the inputs up to the models:")
        for i, (rung, sks, q) in enumerate(CHECKS, 1): print(f"  {i}. {rung:20s} -> {', '.join(sks)}\n       {q}")
    elif a.cmd == "init": print(json.dumps(init(a.dir, a.name, a.target, a.modality)))
    elif a.cmd == "add": print(json.dumps(add(a.dir, a.file, a.col, a.source, a.stage)))
    elif a.cmd == "record": print(json.dumps(record(a.dir, a.stage, a.file, a.key, a.cols.split(",") if a.cols else None, dict(x.split("=") for x in a.rename.split(",")) if a.rename else None)))
    elif a.cmd == "record-all": print(json.dumps(record_all(a.dir, a.stage, a.from_json, a.cols.split(",") if a.cols else None, a.note)))
    elif a.cmd == "collect": print(json.dumps(collect(a.dir, a.stage, a.files, dict(x.split("=", 1) for x in a.fields.split(",")), a.key_from)))
    elif a.cmd == "gate": print(json.dumps(gate(a.dir, a.stage, a.rule)))
    elif a.cmd == "status": print(json.dumps(status(a.dir), indent=1))
    elif a.cmd == "advance": print(json.dumps(advance(a.dir)))
    else:
        md = report(a.dir, a.top, a.by)
        if a.out: open(a.out, "w").write(md)
        else: sys.stdout.write(md)


def _columns_hint():
    """name the columns of any CSV given on the command line, so a wrong column name is easy to fix"""
    try:
        import os
        return "".join(f"\n  {a} has the columns: " + ", ".join(h.strip() for h in open(a).readline().strip().replace("\t", ",").split(",")) for a in sys.argv[1:] if a.lower().endswith((".csv", ".tsv")) and os.path.isfile(a))
    except Exception: return ""


if __name__ == "__main__":
    try: main()
    except ImportError as e: sys.exit(f"error: this command needs the package {e.name or e}: pip install {(e.name or str(e)).replace('_', '-')}")
    except (ValueError, OSError) as e: sys.exit(f"error: {e}" + (_columns_hint() if "column" in str(e) else ""))
    except KeyError as e: sys.exit(f"error: missing column, key or name {e} in the input{_columns_hint()}\n  if your column has another name, pass it with the skill's column flag (see --help)")
    except (IndexError, StopIteration, EOFError) as e: sys.exit(f"error: input is empty or malformed ({type(e).__name__}{': ' + str(e) if str(e) else ''})")
    except Exception as e:
        if type(e).__name__ in ("UnknownFileTypeError", "BadZipFile", "UnpicklingError"): sys.exit(f"error: cannot read the input file ({type(e).__name__}: {e})")
        raise
