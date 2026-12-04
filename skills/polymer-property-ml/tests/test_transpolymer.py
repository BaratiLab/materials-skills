"""Run: python tests/test_transpolymer.py   (tokenizer and sequences: standard library; the rest need RDKit and numpy)
Fixtures are synthetic: small repeat units with a target that is a known function of the structure."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import transpolymer as T

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

t = T.tokenize("*CC(*)c1ccccc1")
check("polystyrene tokens: '*','C','C','(','*',')','c','1',... (14 tokens, lossless)", t["tokens"][:6] == ["*", "C", "C", "(", "*", ")"] and t["n_tokens"] == 14 and t["lossless"])
check("two-letter elements stay whole: Cl, Br, Si", T.tokenize("*C(Cl)C(Br)[Si]*")["tokens"].count("Cl") == 1 and "Br" in T.tokenize("*C(Br)*")["tokens"] and "Si" in T.tokenize("[Si]")["tokens"])
check("descriptor numbers are single tokens: '$-1.25$300'", T.tokenize("*CC*$-1.25$300")["tokens"][-4:] == ["$", "-1.25", "$", "300"])
pt = T.tokenize("*CC[Pt]C*")
check("an element outside the vocabulary (Pt) is flagged, not silently split", not pt["lossless"] and pt["bracket_atoms_not_in_vocabulary"] == ["Pt"])
check("411-token block: 410 tokens plus 2 special tokens do not fit, 409 do", not T.tokenize("C" * 410)["fits_block_411"] and T.tokenize("C" * 409)["fits_block_411"])
rows = [{"smiles": "*CCO*", "smiles2": "*CC*", "frac": "50", "temp": "300", "y": "1"}, {"smiles": "*CCO*", "smiles2": "", "frac": "100", "temp": "350", "y": "2"}]
s = T.sequences(rows, "smiles", ["temp"], "smiles2", "frac")
check("sequence: copolymer joined with '.', descriptors with '$' (TransPolymer layout)", s[0]["sequence"] == "*CCO*.*CC*$300" and s[1]["sequence"] == "*CCO*$350")
check("sequence: missing descriptor column raises", raises(T.sequences, rows, "smiles", ["pressure"]))

try:
    import rdkit, numpy as np  # noqa
except ImportError:
    print(f"SKIP RDKit checks\n\n{ok} checks passed"); sys.exit(0)

rot = T.rotations("*CC(*)c1ccccc1", None)
check("rotations: first string is RDKit's non-canonical original, all distinct, all the same polymer", len(rot) == len(set(rot)) > 3 and len({T.canon(r) for r in rot}) == 1)
check("rotations: --n caps the count", len(T.rotations("*CC(*)c1ccccc1", 3)) == 3)
check("rotations: invalid SMILES raises", raises(T.rotations, "*C(C("))

units = ["*CC*", "*CC(C)*", "*CC(*)c1ccccc1", "*CC(*)Cl", "*CC(*)(C)C(=O)OC", "*CC(*)O", "*CCO*", "*CCCO*", "*CCCCO*", "*c1ccc(*)cc1", "*CC(*)C#N", "*CC(*)F",
         "*C(F)(F)C(*)(F)F", "*CC(*)CC", "*CC(*)CCC", "*CC(*)CCCC", "*NCCCCCC(=O)*", "*OC(=O)CCCCC*", "*CC(*)c1ccncc1", "*CC(*)OC(C)=O", "*CC(*)C(=O)O", "*CC(*)C(N)=O",
         "*Oc1ccc(*)cc1", "*Sc1ccc(*)cc1", "*CC(*)Br", "*C=CC*", "*CC=C(C)C*", "*CC(*)c1ccc(C)cc1", "*CC(*)c1ccc(Cl)cc1", "*CC(*)N"]
from rdkit import Chem
data = []
for u in units:
    m = Chem.MolFromSmiles(u); nc = sum(a.GetSymbol() == "C" for a in m.GetAtoms()); ar = sum(a.GetIsAromatic() for a in m.GetAtoms())
    for temp in (300, 350):
        data.append({"smiles": u, "temp": str(temp), "y": str(round(0.5 * nc + 0.8 * ar + 0.01 * (temp - 300), 4))})
sm = T.summary(data, "smiles", "y")
check("summary: 60 rows, 30 distinct polymers, every polymer repeated (warns)", sm["rows"] == 60 and sm["distinct_polymers"] == 30 and sm["polymers_with_repeats"] == 30 and "warning" in sm)
out, rep = T.split(data, "smiles", 5)
check("split: both rows of a polymer land in the same fold", all(len({r["fold"] for r in out if r["polymer"] == p}) == 1 for p in {r["polymer"] for r in out}))
check("split: a random split would leak most test rows (each polymer has a twin)", rep["random_split_leaky_fraction"] > 0.5)
check("split: non-canonical spellings are grouped together", T.split([{"smiles": "*CC(*)c1ccccc1"}, {"smiles": "c1ccc(C(*)C*)cc1"}, {"smiles": "*CC*"}], "smiles", 2)[1]["distinct_polymers"] == 2)
train = [r for r in out if r["fold"] != 0]; test = [r for r in out if r["fold"] == 0]
check("audit: grouped folds are clean", T.audit(train, test, "smiles")["clean"])
aug = T.augment(train, "smiles", 3)
check("augment then audit: augmented training rows still exclude test polymers", T.audit(aug, test, "smiles")["clean"] and len(aug) > len(train))
check("audit catches leakage when augmentation precedes the split", not T.audit(T.augment(data, "smiles", 3), test, "smiles")["clean"])
b = T.baseline(data, "smiles", "y", ["temp"], 5)
check("baseline: ridge or k-NN on fingerprints beats the mean with polymer-grouped folds", b["beats_mean"] and b["cv"][b["best"]]["mae"] < 0.5 * b["cv"]["mean"]["mae"])
check("baseline: copolymer 'A.B' fingerprints are summed", abs(T.fingerprints([{"smiles": "*CC*.*CC*"}], "smiles").sum() - 2 * T.fingerprints([{"smiles": "*CC*"}], "smiles").sum()) < 1e-9)
print(f"\n{ok} checks passed")
