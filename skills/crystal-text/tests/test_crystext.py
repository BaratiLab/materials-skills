"""Run: python tests/test_crystext.py   (numpy, ase; spglib for space groups). Prototype crystals built with ase."""
import os, sys, tempfile, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try:
    from ase.build import bulk
    from ase.io import write
except ImportError: print("SKIP: ase is required"); sys.exit(0)
import crystext as C

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
try: import spglib  # noqa
except ImportError: spglib = None

d = tempfile.mkdtemp()
write(os.path.join(d, "GaAs.cif"), bulk("GaAs", "zincblende", a=5.653)); write(os.path.join(d, "NaCl.cif"), bulk("NaCl", "rocksalt", a=5.64)); write(os.path.join(d, "Mg.cif"), bulk("Mg", "hcp", a=3.21, c=5.21))
g = C.describe(os.path.join(d, "GaAs.cif"))
check("describe: GaAs formula, two sites, Ga-As distance a*sqrt3/4 = 2.448 A, coordination 4", "Formula: AsGa" in g["text"] or "Formula: GaAs" in g["text"])
check("describe: nearest neighbour and tetrahedral coordination", "Nearest-neighbour distance: 2.448" in g["text"] and "Mean coordination: 4.00" in g["text"])
check("describe: density of GaAs 5.32 g/cm3", "Density: 5.31" in g["text"] or "Density: 5.32" in g["text"])
if spglib:
    check("describe: zincblende is F-43m (216), cubic; hcp Mg is P6_3/mmc (194), hexagonal", g["space_group_number"] == 216 and g["crystal_system"] == "cubic" and C.describe(os.path.join(d, "Mg.cif"))["space_group_number"] == 194)
else:
    check("describe: without spglib the crystal system is 'unknown', not guessed", g["crystal_system"] == "unknown")
rows = C.table(d)
check("table: three descriptions", len(rows) == 3)
bad = [{"id": "GaAs", "text": g["text"] + " Band gap: 1.42 eV."}, {"id": "NaCl", "text": rows[1]["text"]}]
check("leak: a description stating the band gap is caught; a clean one is not", C.leak(bad, "band_gap")["mention_target"] == 1 and C.leak(rows, "band_gap")["clean"])
check("leak: the formula GaP is not a mention of a band gap", C.leak([{"id": "GaP", "text": "Formula: GaP. Elements: Ga, P. Crystal system: cubic."}], "band_gap")["clean"])
val = [{"id": "GaAs", "text": g["text"] + " Formation energy 1.42."}]
check("leak: the target value hidden under another name is caught", C.leak(val, "band_gap", {"GaAs": 1.42})["contain_target_value"] == 1)
check("lengths: template descriptions are well under 512 tokens", C.lengths(rows)["over_limit"] == 0)
print(f"\n{ok} checks passed")
