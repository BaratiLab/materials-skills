#!/usr/bin/env python3
"""Tabulate adsorb.py energy outputs: python tools/summarize_adsorption.py DIR > table.csv
The lowest-energy minimum is the predicted site. Experimental low-coverage CO site preferences (atop on Cu and Pt, hollow on Pd, Rh atop) are summarized in the paper, not asserted here."""
import glob, json, os, sys
print("metal,calculator,best_final_site,best_E_ads_eV,second_site,second_E_ads_eV,n_unique_minima,all_converged")
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    metal, calc = os.path.basename(f)[:-5].split("_", 1); d = json.load(open(f)); u = sorted(d["unique_minima"], key=lambda x: x["E_ads_eV"])
    s = u[1] if len(u) > 1 else None
    print(f"{metal},{calc},{u[0]['final_site']},{u[0]['E_ads_eV']},{s['final_site'] if s else ''},{s['E_ads_eV'] if s else ''},{len(u)},{all(x['converged'] for x in u)}")
