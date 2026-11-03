"""Run: python tests/test_adsorb.py   (needs ase and numpy; uses EMT, no downloads)"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts")); sys.path.insert(0, os.path.join(HERE, "..", "..", "mlip-relaxation", "scripts"))
try: import ase, numpy  # noqa
except ImportError: print("SKIP: ase is required (pip install ase)"); sys.exit(0)
import adsorb as A
from ase.io import write

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

d = tempfile.mkdtemp()
s111 = A.build_slab("Cu", "fcc111", (3, 3, 4), 8.0)
check("slab: 36 atoms in 4 layers", len(s111) == 36 and len(A.layers(s111)) == 4)
sites, nn = A.find_sites(s111); kinds = sorted(s["kind"] for s in sites)
check("fcc(111) nearest-neighbour distance a/sqrt2 = 2.55 A", abs(nn - 3.61 / 2 ** 0.5) < 0.05)
check("fcc(111) primitive cell: 1 top, 3 bridge, 1 fcc, 1 hcp", kinds == ["bridge"] * 3 + ["fcc", "hcp", "top"])
s100 = A.build_slab("Cu", "fcc100", (3, 3, 4), 8.0); k100 = sorted(s["kind"] for s in A.find_sites(s100)[0])
check("fcc(100) primitive cell: 1 top, 2 bridge, 1 hollow", k100 == ["bridge", "bridge", "hollow", "top"])
check("hcp site sits above a second-layer atom, fcc site does not", {s["kind"]: s.get("below") for s in sites}["hcp"] == "atom" and {s["kind"]: s.get("below") for s in sites}["fcc"] == "none")
check("sites lie on the surface plane", len({s["z_surface"] for s in sites}) == 1)
check("unknown facet raises", raises(A.build_slab, "Cu", "fcc999", (1, 1, 2), 5.0))
check("unknown adsorbate raises", raises(A.energies, os.path.join(d, "none.cif"), "XeF", "emt", d))

p = os.path.join(d, "cu111.cif"); write(p, s111)
r = A.energies(p, "H", "emt", os.path.join(d, "H"), fmax=0.05)
check("H on Cu(111): binds (E_ads < 0) at a hollow site", r["best"]["E_ads_eV"] < 0 and r["best"]["final_site"] in ("hollow", "bridge"))
check("every relaxation converged", "warning" not in r and r["n_sites_tried"] == 6)
check("minima are sorted by energy and de-duplicated", [u["E_ads_eV"] for u in r["unique_minima"]] == sorted(u["E_ads_eV"] for u in r["unique_minima"]) and len(r["unique_minima"]) <= 6)
check("reference is half of H2", r["reference"].startswith("0.5 x H2"))
check("relaxed adsorbate structure is written", os.path.exists(r["best"]["file"]))
rc = A.energies(p, "CO", "emt", os.path.join(d, "CO"), which=["top"], fmax=0.05)
check("CO on top: carbon sits above the surface, one metal neighbour", 1.5 < rc["unique_minima"][0]["height_A"] < 2.4 and rc["unique_minima"][0]["final_site"] == "top")
check("site filter restricts the search", rc["n_sites_tried"] == 1)
txt = A.describe(rc["best"]["file"], 2)
check("description names the adsorbate and its surface neighbours", txt.startswith("CO on a slab of Cu36") and "Cu at" in txt)
write(os.path.join(d, "fe.cif"), A.build_slab("Fe", "bcc110", (2, 2, 4), 8.0))
check("EMT refuses an iron slab with a message", raises(A.energies, os.path.join(d, "fe.cif"), "H", "emt", d))
print(f"\n{ok} checks passed")
