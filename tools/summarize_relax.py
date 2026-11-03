#!/usr/bin/env python3
"""Tabulate relax.py JSON outputs against experimental lattice constants: python tools/summarize_relax.py DIR > table.csv"""
import glob, json, os, sys
# room-temperature lattice constants of the conventional cubic cell, angstrom (standard tabulated values)
EXPT = {"Cu": 3.615, "Ag": 4.086, "Au": 4.078, "Ni": 3.524, "Pd": 3.891, "Pt": 3.924, "Al": 4.050, "Fe": 2.866, "W": 3.165, "Mo": 3.147, "Si": 5.431, "Ge": 5.658, "GaAs": 5.653,
        "ZnS": 5.409, "NaCl": 5.640, "KCl": 6.293, "LiF": 4.026, "MgO": 4.212, "CaF2": 5.463, "CsCl": 4.123, "SrTiO3": 3.905}
print("material,calculator,a_expt_A,a_relaxed_A,error_pct,converged,steps")
errs = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    name, calc = os.path.basename(f)[:-5].rsplit("_", 1)[0], "mace-mp" if f.endswith("mace-mp.json") else "emt"
    d = json.load(open(f)); a = d["lattice_A"][0]; e = 100 * (a - EXPT[name]) / EXPT[name]
    errs.setdefault(calc, []).append(abs(e))
    print(f"{name},{calc},{EXPT[name]},{a:.4f},{e:+.2f},{d['converged']},{d['steps']}")
for c, v in errs.items(): print(f"# mean absolute error {c}: {sum(v)/len(v):.2f}% over {len(v)} materials", file=sys.stderr)
