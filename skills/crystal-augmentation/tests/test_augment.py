"""Run: python tests/test_augment.py   (numpy, ase). Small prototype crystals built with ase."""
import csv, os, sys, tempfile, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
try:
    import numpy as np
    from ase.build import bulk
    from ase.io import read, write
except ImportError: print("SKIP: numpy and ase are required"); sys.exit(0)
import augment as A

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

d = tempfile.mkdtemp(); src = os.path.join(d, "src"); os.makedirs(src)
write(os.path.join(src, "NaCl.cif"), bulk("NaCl", "rocksalt", a=5.64, cubic=True)); write(os.path.join(src, "Si.cif"), bulk("Si", "diamond", a=5.43, cubic=True)); write(os.path.join(src, "Cu.cif"), bulk("Cu", "fcc", a=3.61, cubic=True))
out = os.path.join(d, "aug"); r = A.augment(src, out, ["perturb", "rotate", "swap", "translate", "supercell", "remove"], n=2, sigma=0.03, frac=0.25)
check("augment: 3 parents x (5 ops x 2 + supercell) = 33 children with lineage", r["children"] == 33 and os.path.exists(r["lineage"]))
lin = list(csv.DictReader(open(r["lineage"])))
check("lineage: removal is marked as not label-preserving, the rest are", all((l["label_preserving"] == "0") == (l["op"] == "remove") for l in lin))
c = A.check(out, r["lineage"], src)
check("check: every child passes (composition kept except removals, no atoms closer than 0.7 A)", c["failed"] == 0)
p = read(os.path.join(src, "NaCl.cif"))
for op in ("rotate", "swap", "translate"):
    ch = read(os.path.join(out, f"NaCl__{op}0.cif"))
    check(f"{op}: volume and nearest-neighbour distance unchanged (rigid)", abs(ch.get_volume() - p.get_volume()) < 1e-6 * p.get_volume() and abs(A.mindist(ch) - A.mindist(p)) < 1e-4)
sc = read(os.path.join(out, "Cu__supercell0.cif")); check("supercell: 2x atoms, same volume per atom", len(sc) == 8 and abs(sc.get_volume() / len(sc) - read(os.path.join(src, "Cu.cif")).get_volume() / 4) < 1e-6)
rm = read(os.path.join(out, "Si__remove0.cif")); check("remove: 25% of 8 Si sites removed", len(rm) == 6)
pt = read(os.path.join(out, "Cu__perturb0.cif")); ref = read(os.path.join(src, "Cu.cif")); df = pt.get_scaled_positions() - ref.get_scaled_positions(); df -= np.round(df)
disp = np.sqrt(((df @ ref.cell.array) ** 2).sum(1)).mean()   # minimum image: CIF output wraps atoms into the cell
check("perturb: mean displacement ~ sqrt(3) x 0.03 A", 0.02 < disp < 0.09)
def wl(p, ids):
    with open(p, "w", newline="") as f: w = csv.writer(f); w.writerow(["id"]); w.writerows([[i] for i in ids])
wl(os.path.join(d, "tr.csv"), ["NaCl", "NaCl__rotate0", "Si"]); wl(os.path.join(d, "te.csv"), ["Cu"])
check("audit: clean split (test parent never augmented into train)", A.audit(os.path.join(d, "tr.csv"), os.path.join(d, "te.csv"), r["lineage"])["clean"])
wl(os.path.join(d, "te2.csv"), ["NaCl__swap1", "Cu"])
a2 = A.audit(os.path.join(d, "tr.csv"), os.path.join(d, "te2.csv"), r["lineage"])
check("audit: an augmented NaCl in test is caught as leakage", not a2["clean"] and a2["test_with_parent_in_train"] == 1)
check("unknown operation raises", raises(A.op, read(os.path.join(src, "Cu.cif")), "shear", np.random.default_rng(0)))
print(f"\n{ok} checks passed")
