#!/usr/bin/env python3
"""Turn adsorb.py energy outputs into the table adsorption-energy-ml reads:  python tools/make_adsorption_table.py DIR > systems.csv
DIR holds files named METAL_FACET_ADSORBATE.json. One row per distinct relaxed binding site: adsorbate, bulk, miller, site (the surface elements bonded to the adsorbate), energy."""
import csv, glob, json, os, sys
MILLER = {"fcc111": "111", "fcc100": "100", "fcc110": "110"}
w = csv.writer(sys.stdout); w.writerow(["adsorbate", "bulk", "miller", "site", "energy"])
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    metal, facet, ads = os.path.basename(f)[:-5].split("_"); d = json.load(open(f))
    for m in d["unique_minima"]:
        if not m["converged"]: continue
        surf = sorted(el for el, dist in m["neighbours"] if el == metal)
        if not surf: continue
        w.writerow(["*" + ads, metal, MILLER[facet], " ".join(surf), m["E_ads_eV"]])
