#!/usr/bin/env python3
"""Compare catalyst-screening verdicts with Catalyst-Agent's own logs.
python tools/summarize_catalyst_agent.py orr experiments/data/catalyst_agent_orr.csv screened_orr.csv
python tools/summarize_catalyst_agent.py co2rr experiments/data/catalyst_agent_co2rr.csv screened_co2rr.csv
Rows are matched by position: screen.py keeps the input order."""
import csv, json, sys
kind, src, out = sys.argv[1:4]
S = list(csv.DictReader(open(src))); O = list(csv.DictReader(open(out)))
assert len(S) == len(O) and all(s["material"] == o["material"] for s, o in zip(S, O)), "screened rows do not line up with the input"
ok = lambda o: o["pass"] in ("True", "true", "1")
if kind == "orr":
    ours = sorted({o["material"] for o in O if ok(o)}); log_success = sorted({s["material"] for s in S if s["log_section"] == "Success"})
    r = {"facets": len(S), "materials": len({s["material"] for s in S}), "materials_passing_unmodified": len(ours), "log_success_materials": len(log_success),
         "passing_but_not_in_log_success": sorted(set(ours) - set(log_success)),
         "log_success_not_passing_unmodified": sorted(set(log_success) - set(ours)),
         "note": "log successes that do not pass unmodified reached the window only after strain or doping (see the log's Run lines)"}
else:
    dis = [{"material": s["material"], "run": s["run"], "E_CO": s["E_CO"], "E_H": s["E_H"], "formation_energy": s["formation_energy_eV_atom"] or None, "log": s["log_verdict"], "screen": "PASS" if ok(o) else "FAIL", "reasons": o["reasons"]}
           for s, o in zip(S, O) if ok(o) != (s["log_verdict"] == "PASS")]
    r = {"surfaces": len(S), "materials": len({s["material"] for s in S}), "verdicts_agree": len(S) - len(dis), "disagreements": dis}
print(json.dumps(r, indent=1))
