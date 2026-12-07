#!/usr/bin/env python3
"""Reaction-specific catalyst screening (Catalyst-Agent): descriptor windows, pass/fail per facet, ORR and HER thermodynamics, strain and dopant nudges.

  targets   python screen.py targets [--reaction ORR]                               descriptor windows per reaction (references/reactions.json)
  screen    python screen.py screen energies.csv --reaction CO2RR [--set E_H=0.3:] [--out screened.csv]
                                                                                    pass/fail per material and facet with the reason, best facet per material
  orr       python screen.py orr --g-oh 0.9 [--g-o 2.4] [--g-ooh 4.1] [--from-electronic]
                                                                                    4e- ORR step free energies, limiting potential and overpotential (computational hydrogen electrode)
  her       python screen.py her --e-h -0.25                                        dG_H = E_H + 0.24 eV and distance from thermoneutral
  suggest   python screen.py suggest --reaction ORR --set-value E_OH=1.25           which way to push binding, and the strain sign Catalyst-Agent uses for it
  modify    python screen.py modify slab.cif --strain 0.02 [--dope Ti:Zr] --out new.cif
                                                                                    in-plane strain (positive = compressive, as in Catalyst-Agent) and top-layer substitution (needs ase)
  trial     python screen.py trial log.jsonl --material SrTiO3 --facet 001 --run 1 --change "strain -1%" --set-value E_OH=0.99 --reaction ORR
                                                                                    append one run to a trial log and report whether it passes

CSV columns for `screen`: material, facet, and one column per descriptor (E_OH; E_N and E_N2; E_CO, E_H and formation_energy_eV_atom; dG_H or E_H).
All energies in eV, electronic adsorption energies referenced to gas molecules from the same calculator. Standard library only, except `modify`.
"""
import argparse, csv, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REACTIONS = json.load(open(os.path.join(HERE, "..", "references", "reactions.json")))
U_EQ = 1.23                  # V vs RHE, O2 + 4(H+ + e-) -> 2 H2O
ZPE_TS = {"OH": 0.35, "O": 0.05, "OOH": 0.40, "H": 0.24}   # dG = dE + dZPE - T dS at 298 K (Norskov et al. 2004, 2005); approximate, metal surfaces
SCALING_OOH = 3.2            # dG_OOH ~ dG_OH + 3.2 eV (universal scaling, Man et al. 2011)


def windows(reaction, overrides=()):
    if reaction not in REACTIONS or reaction.startswith("_"): raise ValueError(f"unknown reaction '{reaction}'; choose from {', '.join(k for k in REACTIONS if not k.startswith('_'))}")
    r = REACTIONS[reaction]; w = {k: [v["min"], v["max"]] for k, v in r["descriptors"].items()}
    w.update({k: [v["min"], v["max"]] for k, v in r.get("derived", {}).items()})
    for o in overrides:
        if "=" not in o or ":" not in o: raise ValueError(f"--set needs NAME=lo:hi (either side may be empty), got '{o}'")
        k, rng = o.split("=", 1); lo, hi = rng.split(":", 1)
        w[k.strip()] = [float(lo) if lo.strip() else None, float(hi) if hi.strip() else None]
    return w


def derive(reaction, vals):
    out = dict(vals)
    if reaction == "NRR" and out.get("E_N") is not None and out.get("E_N2") is not None: out["delta_N_minus_N2"] = out["E_N"] - out["E_N2"]
    if reaction == "HER" and out.get("dG_H") is None and out.get("E_H") is not None: out["dG_H"] = out["E_H"] + ZPE_TS["H"]
    return out


def judge(reaction, vals, w):
    """Pass only when every windowed descriptor is present and inside its window; a missing value fails (absence of evidence never passes)."""
    v = derive(reaction, vals); reasons = []; dist = 0.0; unwindowed = []
    for k, (lo, hi) in w.items():
        if lo is None and hi is None: unwindowed.append(k); continue
        x = v.get(k)
        if x is None or (isinstance(x, float) and math.isnan(x)): reasons.append(f"{k} missing"); dist += 1e3; continue
        if lo is not None and x < lo: reasons.append(f"{k}={x:+.3f} below {lo:+.2f} ({'binds too strongly' if k.startswith(('E_', 'dG_')) else 'too low'})"); dist += lo - x
        if hi is not None and x > hi: reasons.append(f"{k}={x:+.3f} above {hi:+.2f} ({'binds too weakly' if k.startswith(('E_', 'dG_')) else 'too high'})"); dist += x - hi
    return {"pass": not reasons, "reasons": reasons, "distance_to_window_eV": round(dist, 4), "unwindowed": unwindowed,
            **{k: round(x, 4) for k, x in v.items() if isinstance(x, float)}}


def num(s):
    try: return float(s) if s not in (None, "") else None
    except ValueError: return None


def screen(path, reaction, overrides=(), out=None):
    w = windows(reaction, overrides); rows = list(csv.DictReader(open(path)))
    if not rows: raise ValueError("empty CSV")
    if "material" not in rows[0]: raise ValueError("CSV needs a 'material' column (and usually 'facet')")
    res = []
    for r in rows:
        vals = {k: num(r.get(k)) for k in set(w) | {"E_H", "E_N", "E_N2"} if k in r}
        j = judge(reaction, vals, w); res.append({"material": r["material"], "facet": r.get("facet", ""), **{k: v for k, v in j.items() if k not in ("reasons", "unwindowed")}, "reasons": "; ".join(j["reasons"])})
    best = {}
    for r in res:
        b = best.get(r["material"])
        if b is None or (r["pass"], -r["distance_to_window_eV"]) > (b["pass"], -b["distance_to_window_eV"]): best[r["material"]] = r
    unw = [k for k, (lo, hi) in w.items() if lo is None and hi is None and k != "E_N2"]
    summary = {"reaction": reaction, "windows": {k: v for k, v in w.items() if v != [None, None]}, "rows": len(res), "rows_pass": sum(r["pass"] for r in res),
               "materials": len(best), "materials_with_a_passing_facet": sorted(m for m, b in best.items() if b["pass"]),
               "near_misses": sorted(({"material": m, "facet": b["facet"], "distance_eV": b["distance_to_window_eV"], "why": b["reasons"]} for m, b in best.items() if not b["pass"] and b["distance_to_window_eV"] < 0.3), key=lambda x: x["distance_eV"]),
               "caveat": "descriptor windows triage surfaces; they do not predict activity, stability under bias or selectivity"}
    if unw: summary["warning"] = f"no window set for {', '.join(unw)}: only the other rules were applied (use --set {unw[0]}=lo:hi)"
    if out:
        with open(out, "w", newline="") as f:
            keys = list(dict.fromkeys(k for r in res for k in r)); wr = csv.DictWriter(f, fieldnames=keys, lineterminator="\n"); wr.writeheader(); wr.writerows(res)
        summary["out"] = out
    return summary


def orr(g_oh, g_o=None, g_ooh=None, from_electronic=False):
    """Associative 4e- ORR at U = 0 V vs RHE: O2 -> *OOH -> *O -> *OH -> H2O. Limiting potential U_L = min step free energy (reduction direction)."""
    if from_electronic:
        g_oh += ZPE_TS["OH"]; g_o = None if g_o is None else g_o + ZPE_TS["O"]; g_ooh = None if g_ooh is None else g_ooh + ZPE_TS["OOH"]
    assumed = []
    if g_ooh is None: g_ooh = g_oh + SCALING_OOH; assumed.append(f"dG_OOH = dG_OH + {SCALING_OOH} (scaling)")
    if g_o is None: g_o = 2 * g_oh; assumed.append("dG_O = 2 dG_OH (scaling)")
    steps = {"O2 -> *OOH": g_ooh - 4 * U_EQ, "*OOH -> *O": g_o - g_ooh, "*O -> *OH": g_oh - g_o, "*OH -> H2O": -g_oh}
    u_l = min(-dg for dg in steps.values()); pds = max(reversed(list(steps)), key=lambda k: round(steps[k], 9))   # ties go to the later step
    return {"dG_OH": round(g_oh, 3), "dG_O": round(g_o, 3), "dG_OOH": round(g_ooh, 3), "step_dG_eV_at_0V": {k: round(v, 3) for k, v in steps.items()},
            "limiting_potential_V": round(u_l, 3), "overpotential_V": round(U_EQ - u_l, 3), "potential_determining_step": pds,
            "side": "binds too strongly (removal of *OH limits)" if pds == "*OH -> H2O" else "binds too weakly (*OOH formation limits)" if pds == "O2 -> *OOH" else "intermediate step limits",
            "assumed": assumed, "corrections": f"ZPE-TS added {ZPE_TS['OH']}/{ZPE_TS['O']}/{ZPE_TS['OOH']} eV to OH/O/OOH" if from_electronic else "inputs taken as free energies",
            "volcano_top": f"with scaling only, U_L peaks near {round((4 * U_EQ - SCALING_OOH) / 2, 2)} V at dG_OH = {round((4 * U_EQ - SCALING_OOH) / 2, 2)} eV"}


def her(e_h=None, g_h=None):
    if g_h is None:
        if e_h is None: raise ValueError("give --e-h or --g-h")
        g_h = e_h + ZPE_TS["H"]
    return {"E_H": e_h, "dG_H": round(g_h, 3), "abs_dG_H": round(abs(g_h), 3), "side": "thermoneutral" if abs(g_h) <= 0.1 else ("binds H too strongly (desorption limits)" if g_h < 0 else "binds H too weakly (adsorption limits)"),
            "in_window_-0.2_0.2": abs(g_h) <= 0.2, "correction": f"dG_H = E_H + {ZPE_TS['H']} eV" if e_h is not None else "input is a free energy"}


STRONGER = "tensile strain (negative strain here) or a more reactive (earlier transition metal) dopant"
WEAKER = "compressive strain (positive strain here) or a more noble (later, filled-d) dopant"


def suggest(reaction, values, overrides=()):
    w = windows(reaction, overrides); j = judge(reaction, values, w); advice = []
    for k, (lo, hi) in w.items():
        x = derive(reaction, values).get(k)
        if x is None or (lo is None and hi is None) or not k.startswith(("E_", "dG_")): continue
        if lo is not None and x < lo: advice.append({"descriptor": k, "move": "weaken binding", "by_eV": round(lo - x, 3), "try": WEAKER})
        if hi is not None and x > hi: advice.append({"descriptor": k, "move": "strengthen binding", "by_eV": round(x - hi, 3), "try": STRONGER})
    moves = {a["move"] for a in advice}
    return {**j, "advice": advice, "conflict": len(moves) > 1, "rules": ["start with the smallest change (strain of 1-2 %) before doping; change one knob per run",
            "recompute every descriptor after a change: a knob that fixes one can break another (CO2RR CO* and H* move together)",
            "d-band picture: compressive strain narrows and lowers the d band and weakens binding on late transition metals; it is a heuristic, and oxides need not follow it",
            "strains above ~3-5 % are hard to realise; report them as a direction, not a design"]}


def modify(path, strain=0.0, dope=None, out=None):
    try: from ase.io import read, write
    except ImportError: raise ValueError("modify needs ase: pip install ase")
    a = read(path); info = {"input": path, "n_atoms": len(a)}
    if dope:
        if ":" not in dope: raise ValueError("--dope needs OLD:NEW, e.g. Ti:Zr")
        old, new = dope.split(":"); z = a.positions[:, 2]; cand = [i for i, s in enumerate(a.get_chemical_symbols()) if s == old]
        if not cand: raise ValueError(f"no {old} atom in the structure")
        i = max(cand, key=lambda k: z[k]); a[i].symbol = new; info["dope"] = {"index": int(i), "from": old, "to": new, "height_A": round(float(z[i]), 3), "note": "top-most atom of that element, as in Catalyst-Agent"}
    if strain:
        if abs(strain) > 0.1: raise ValueError("|strain| above 10 % is not a physical nudge")
        c = a.cell.array.copy(); c[0] *= (1 - strain); c[1] *= (1 - strain); a.set_cell(c, scale_atoms=True)
        info["strain"] = {"value": strain, "percent": round(abs(strain) * 100, 2), "type": "compressive" if strain > 0 else "tensile", "applied_to": "in-plane cell vectors a and b; atoms scaled"}
    if out: write(out, a); info["out"] = out
    info["next"] = "re-run the adsorption energies (catalyst-adsorption or AdsorbML) on the modified slab with the same calculator, then `trial`"
    return info


def trial(log, reaction, material, facet, run, change, values, overrides=()):
    j = judge(reaction, values, windows(reaction, overrides))
    rec = {"material": material, "facet": facet, "run": run, "change": change or "none (pristine)", "reaction": reaction, "values": values, "pass": j["pass"], "reasons": j["reasons"]}
    with open(log, "a") as f: f.write(json.dumps(rec) + "\n")
    hist = [json.loads(l) for l in open(log) if l.strip()]; mine = [h for h in hist if h["material"] == material and h["facet"] == facet]
    return {**rec, "runs_for_this_surface": len(mine), "first_pass_run": next((h["run"] for h in mine if h["pass"]), None)}


def kv(items):
    out = {}
    for s in items or []:
        if "=" not in s: raise ValueError(f"--set-value needs NAME=value, got '{s}'")
        k, v = s.split("=", 1); out[k.strip()] = float(v)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("targets"); s.add_argument("--reaction")
    s = sub.add_parser("screen"); s.add_argument("csv"); s.add_argument("--reaction", required=True); s.add_argument("--set", action="append", default=[]); s.add_argument("--out")
    s = sub.add_parser("orr"); s.add_argument("--g-oh", type=float, required=True); s.add_argument("--g-o", type=float); s.add_argument("--g-ooh", type=float); s.add_argument("--from-electronic", action="store_true")
    s = sub.add_parser("her"); s.add_argument("--e-h", type=float); s.add_argument("--g-h", type=float)
    s = sub.add_parser("suggest"); s.add_argument("--reaction", required=True); s.add_argument("--set-value", action="append", required=True); s.add_argument("--set", action="append", default=[])
    s = sub.add_parser("modify"); s.add_argument("cif"); s.add_argument("--strain", type=float, default=0.0); s.add_argument("--dope"); s.add_argument("--out", required=True)
    s = sub.add_parser("trial"); s.add_argument("log"); s.add_argument("--reaction", required=True); s.add_argument("--material", required=True); s.add_argument("--facet", default="")
    s.add_argument("--run", type=int, required=True); s.add_argument("--change", default=""); s.add_argument("--set-value", action="append", required=True); s.add_argument("--set", action="append", default=[])
    a = ap.parse_args()
    if a.cmd == "targets": o = {k: v for k, v in REACTIONS.items() if (a.reaction is None and not k.startswith("_")) or k == a.reaction} or windows(a.reaction)
    elif a.cmd == "screen": o = screen(a.csv, a.reaction, a.set, a.out)
    elif a.cmd == "orr": o = orr(a.g_oh, a.g_o, a.g_ooh, a.from_electronic)
    elif a.cmd == "her": o = her(a.e_h, a.g_h)
    elif a.cmd == "suggest": o = suggest(a.reaction, kv(a.set_value), a.set)
    elif a.cmd == "modify": o = modify(a.cif, a.strain, a.dope, a.out)
    else: o = trial(a.log, a.reaction, a.material, a.facet, a.run, a.change, kv(a.set_value), a.set)
    print(json.dumps(o, indent=1))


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
