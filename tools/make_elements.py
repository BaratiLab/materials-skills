#!/usr/bin/env python3
"""Regenerate the bundled element table (skills/*/references/elements.json) from pymatgen. Needs pymatgen; the skills themselves do not."""
import json, sys, warnings
warnings.filterwarnings("ignore")
from pymatgen.core import Element

def val(x):
    try: v = float(x); return None if v != v else round(v, 5)
    except (TypeError, ValueError): return None

def build():
    out = {}
    for z in range(1, 95):
        e = Element.from_Z(z)
        ox = sorted(int(o) for o in (e.common_oxidation_states or ()))
        try: ve = e.valence
        except Exception: ve = None
        out[e.symbol] = {"Z": z, "mass": val(e.atomic_mass), "X": val(e.X), "r_atomic": val(e.atomic_radius), "r_metallic": val(e.metallic_radius),
                         "group": int(e.group), "row": int(e.row), "block": e.block, "melting_K": val(e.melting_point), "density_g_cm3": (None if val(e.density_of_solid) is None else round(val(e.density_of_solid) / 1000, 5)),
                         "common_oxidation_states": ox, "oxidation_states": sorted(int(o) for o in (e.oxidation_states or ())), "vec": None}
    return out

# valence electron concentration (Guo & Liu): s+d electrons for transition metals, group-derived otherwise
def vec(sym, g, block):
    if block == "d": return g if g <= 10 else 10 + (g - 10)   # groups 3-12 -> number of (n-1)d+ns electrons
    if block == "s": return g
    if block == "p": return g if g <= 12 else g - 10          # 13->3 ... 18->8
    return None

if __name__ == "__main__":
    t = build()
    for s, d in t.items(): d["vec"] = vec(s, d["group"], d["block"]) if d["block"] != "f" else 3
    json.dump(t, open(sys.argv[1] if len(sys.argv) > 1 else "elements.json", "w"), separators=(",", ":"), sort_keys=False)
    print(len(t), "elements")
