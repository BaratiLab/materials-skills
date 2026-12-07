#!/usr/bin/env python3
"""Polymer repeat units: validate polymer SMILES, descriptors, oligomer builder (RDKit).

  check       python polymer.py check "*CC(*)c1ccccc1"                      validity, repeat-unit formula and mass, attachment points, backbone
  descriptors python polymer.py descriptors "*CC(*)c1ccccc1"               logP, TPSA, rings, flexibility, polarity, H-bonding per repeat unit
  oligomer    python polymer.py oligomer "*CC(*)c1ccccc1" --n 6             head-to-tail n-mer capped with hydrogen: SMILES, formula, mass
  table       python polymer.py table units.csv --col smiles --out out.csv  descriptors for many repeat units
  list        python polymer.py list                                        reference repeat units with their known masses

Conventions: a repeat unit is written with exactly two attachment points marked `*` (as in PI1M/PolyInfo, TransPolymer and Polymer-Agent). Copolymers are described by listing the units
and their fractions. The skill validates and describes; learned predictors of Tg, density or conductivity stay in the source papers' code.
"""
import argparse, csv, json, os, sys

REFERENCE = {  # name: (SMILES, repeat-unit mass in g/mol from the monomer formula)
    "polyethylene": ("*CC*", 28.05), "polypropylene": ("*CC(C)*", 42.08), "polystyrene": ("*CC(*)c1ccccc1", 104.15), "PVC": ("*CC(*)Cl", 62.50),
    "PMMA": ("*CC(*)(C)C(=O)OC", 100.12), "PTFE": ("*C(F)(F)C(*)(F)F", 100.02), "PET": ("*OCCOC(=O)c1ccc(C(=O)*)cc1", 192.17), "nylon-6,6": ("*NCCCCCCNC(=O)CCCCC(=O)*", 226.32),
    "PVA": ("*CC(*)O", 44.05), "polycarbonate (BPA)": ("*Oc1ccc(C(C)(C)c2ccc(OC(=O)*)cc2)cc1", 254.28),
}


def need():
    try: from rdkit import Chem  # noqa
    except ImportError: raise ValueError("RDKit is required: pip install rdkit")


def load(smiles):
    need()
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")
    mol = Chem.MolFromSmiles(smiles.strip())
    if mol is None: raise ValueError(f"invalid SMILES '{smiles}'")
    stars = [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum() == 0]
    if len(stars) != 2: raise ValueError(f"a repeat unit needs exactly two '*' attachment points, found {len(stars)}")
    for i in stars:
        if mol.GetAtomWithIdx(i).GetDegree() != 1: raise ValueError("each '*' must be bonded to exactly one atom")
    if len(Chem.GetMolFrags(mol)) != 1: raise ValueError("repeat unit must be one connected fragment")
    return mol, stars


def capped(mol, stars):
    """The repeat unit with both attachment points replaced by hydrogen: the H-capped monomer-like fragment."""
    from rdkit import Chem
    rw = Chem.RWMol(mol)
    for i in sorted(stars, reverse=True): rw.GetAtomWithIdx(i).SetAtomicNum(1)
    m = rw.GetMol(); Chem.SanitizeMol(m); return Chem.RemoveHs(m)


def backbone_length(mol, stars):
    from rdkit import Chem
    p = Chem.GetShortestPath(mol, stars[0], stars[1]); return len(p) - 2          # atoms between the two attachment points


def check(smiles):
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors
    mol, stars = load(smiles); cap = capped(mol, stars)
    unit = Chem.DeleteSubstructs(mol, Chem.MolFromSmarts("[#0]")); mass_unit = Descriptors.MolWt(cap) - 2 * 1.008
    form = rdMolDescriptors.CalcMolFormula(cap)
    nbr = [mol.GetAtomWithIdx(i).GetNeighbors()[0].GetIdx() for i in stars]
    return {"smiles": Chem.MolToSmiles(mol), "repeat_unit_mass_g_mol": round(mass_unit, 3), "capped_formula": form, "heavy_atoms_per_unit": mol.GetNumHeavyAtoms() - 2,
            "backbone_atoms_between_attachments": backbone_length(mol, stars), "attachment_atoms": nbr, "same_attachment_atom": nbr[0] == nbr[1],
            "stereocentres": len(Chem.FindMolChiralCenters(mol, includeUnassigned=True)), "valid": True}


def descriptors(smiles):
    from rdkit import Chem
    from rdkit.Chem import Crippen, Descriptors, Lipinski, rdMolDescriptors
    mol, stars = load(smiles); cap = capped(mol, stars); n = cap.GetNumHeavyAtoms()
    rot = rdMolDescriptors.CalcNumRotatableBonds(cap); hetero = sum(a.GetAtomicNum() not in (6, 1) for a in cap.GetAtoms())
    arom = sum(a.GetIsAromatic() for a in cap.GetAtoms()); bb = backbone_length(mol, stars)
    return {"heavy_atoms": n, "mass_per_unit": round(Descriptors.MolWt(cap) - 2 * 1.008, 3), "logP": round(Crippen.MolLogP(cap), 3), "TPSA": round(rdMolDescriptors.CalcTPSA(cap), 2),
            "h_donors": Lipinski.NumHDonors(cap), "h_acceptors": Lipinski.NumHAcceptors(cap), "rings": rdMolDescriptors.CalcNumRings(cap), "aromatic_fraction": round(arom / n, 3),
            "fraction_sp3": round(rdMolDescriptors.CalcFractionCSP3(cap), 3), "rotatable_per_heavy_atom": round(rot / n, 3), "heteroatom_fraction": round(hetero / n, 3),
            "backbone_atoms": bb, "side_group_atoms": n - bb, "flexibility_note": "high rotatable fraction and sp3 backbone suggest a low Tg; rings and aromatic fraction raise it (qualitative)"}


def oligomer(smiles, n):
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors
    if n < 1 or n > 200: raise ValueError("--n must be between 1 and 200")
    mol, stars = load(smiles); tail_n, head_n = (mol.GetAtomWithIdx(i).GetNeighbors()[0].GetIdx() for i in stars)
    unit = Chem.RWMol(mol); size = mol.GetNumAtoms()
    chain = Chem.RWMol(mol); offs = [0]; prev_head = None
    for k in range(1, n):
        base = chain.GetNumAtoms(); chain = Chem.RWMol(Chem.CombineMols(chain, mol)); offs.append(base)
    # attachment bookkeeping: join head of unit k to tail of unit k+1, then delete all unused dummies (replaced by H)
    for k in range(n - 1):
        chain.AddBond(offs[k] + head_n, offs[k + 1] + tail_n, Chem.BondType.SINGLE)
    drop = [offs[k] + s for k in range(n) for s in stars if not ((s == stars[1] and k < n - 1) or (s == stars[0] and k > 0))]
    drop += [offs[k] + stars[1] for k in range(n - 1)] + [offs[k] + stars[0] for k in range(1, n)]
    for i in sorted(set(drop), reverse=True): chain.RemoveAtom(i)
    m = chain.GetMol()
    try: Chem.SanitizeMol(m)
    except Exception as e: raise ValueError(f"could not build the oligomer: {e}")
    return {"n": n, "smiles": Chem.MolToSmiles(m), "formula": rdMolDescriptors.CalcMolFormula(m), "mass_g_mol": round(Descriptors.MolWt(m), 3),
            "chain_length_check": "ends are capped with hydrogen; unit connectivity is head-to-tail"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n in ("check", "descriptors"): sub.add_parser(n).add_argument("smiles")
    s = sub.add_parser("oligomer"); s.add_argument("smiles"); s.add_argument("--n", type=int, required=True)
    s = sub.add_parser("table"); s.add_argument("csv"); s.add_argument("--col", default="smiles"); s.add_argument("--out", required=True)
    sub.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "check": print(json.dumps(check(a.smiles), indent=1))
    elif a.cmd == "descriptors": print(json.dumps(descriptors(a.smiles), indent=1))
    elif a.cmd == "oligomer": print(json.dumps(oligomer(a.smiles, a.n), indent=1))
    elif a.cmd == "table":
        rows = list(csv.DictReader(open(a.csv))); out = []; bad = 0
        for r in rows:
            try: out.append({**r, **{k: v for k, v in descriptors(r[a.col]).items() if k != "flexibility_note"}, "valid": 1})
            except (ValueError, KeyError): out.append({**r, "valid": 0}); bad += 1
        with open(a.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in out for k in r)), lineterminator="\n"); w.writeheader(); w.writerows(out)
        print(json.dumps({"rows": len(out), "invalid": bad, "out": a.out}))
    else:
        for k, (s, m) in REFERENCE.items(): print(f"{k:22s} {s:42s} {m}")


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
