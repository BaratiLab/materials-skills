#!/usr/bin/env python3
"""Text descriptions of crystals for language-model property prediction (Text to Band Gap): template strings from CIFs, target-leakage scan and length report.

  describe  python crystext.py describe GaAs.cif [--extra "formation_energy=-0.37"]   one structured description (composition, crystal system, space group, lattice, density, coordination)
  table     python crystext.py table cifs/ --out texts.csv [--props props.csv --id id]   descriptions for a folder, optionally appending property columns as text
  leak      python crystext.py leak texts.csv --target band_gap [--values targets.csv --id id]
            does the text mention the target or contain its value (to 2 decimals)? a description that states the answer is not a prediction task
  lengths   python crystext.py lengths texts.csv [--max-tokens 512]                  word-piece length estimate against an encoder's limit

Space groups need spglib (pip install spglib); without it the crystal system is reported as unknown rather than guessed. ase, numpy.
"""
import argparse, csv, glob, json, os, re, sys

SYSTEMS = [(2, "triclinic"), (15, "monoclinic"), (74, "orthorhombic"), (142, "tetragonal"), (167, "trigonal"), (194, "hexagonal"), (230, "cubic")]


def need():
    try:
        import numpy as np
        from ase.io import read
        return np, read
    except ImportError: raise ValueError("numpy and ase are required")


def spg(a):
    try: import spglib
    except ImportError: return None, None
    r = spglib.get_symmetry_dataset((a.cell.array, a.get_scaled_positions(), a.numbers), symprec=1e-3)
    if r is None: return None, None
    num = r.number if hasattr(r, "number") else r["number"]; sym = r.international if hasattr(r, "international") else r["international"]
    return int(num), str(sym)


def describe(path, extra=None):
    np, read = need(); a = read(path); num, sym = spg(a); system = next((s for n, s in SYSTEMS if num and num <= n), "unknown") if num else "unknown"
    lp = a.cell.cellpar(); n = len(a); vol = a.get_volume(); dens = sum(a.get_masses()) / 6.02214076e23 / (vol * 1e-24)
    from ase.neighborlist import neighbor_list
    I, D = neighbor_list("id", a, 6.0)                       # all periodic images within 6 A
    if len(D) == 0: raise ValueError("no neighbours within 6 A")
    nn = np.array([D[I == i].min() for i in range(n)]); cn = [int((D[I == i] < 1.15 * nn[i]).sum()) for i in range(n)]
    form = a.get_chemical_formula("metal", empirical=True); els = sorted(set(a.get_chemical_symbols()))
    parts = [f"Formula: {form}", f"Elements: {', '.join(els)}", f"Crystal system: {system}", f"Space group: {sym} ({num})" if num else "Space group: unknown",
             f"Lattice: a={lp[0]:.3f} b={lp[1]:.3f} c={lp[2]:.3f} A, alpha={lp[3]:.1f} beta={lp[4]:.1f} gamma={lp[5]:.1f} deg",
             f"Sites: {n}", f"Volume per atom: {vol / n:.2f} A3", f"Density: {dens:.3f} g/cm3", f"Nearest-neighbour distance: {nn.min():.3f} A", f"Mean coordination: {np.mean(cn):.2f}"]
    for k, v in (extra or {}).items(): parts.append(f"{k.replace('_', ' ').capitalize()}: {v}")
    return {"id": os.path.splitext(os.path.basename(path))[0], "text": ". ".join(parts) + ".", "space_group_number": num, "crystal_system": system,
            "note": "structured template; the paper also used LLM-written narratives, which need the same leakage scan"}


def table(folder, props=None, idcol="id"):
    files = sorted(glob.glob(os.path.join(folder, "*.cif")))
    if not files: raise ValueError(f"no CIF files in {folder}")
    P = {}
    if props:
        for r in csv.DictReader(open(props)): P[r[idcol]] = {k: v for k, v in r.items() if k != idcol}
    return [describe(f, P.get(os.path.splitext(os.path.basename(f))[0])) for f in files]


def leak(rows, target, values=None):
    names = {target.lower(), target.lower().replace("_", " ")}
    gap = "gap" in target.lower()
    if gap: names |= {"band gap", "bandgap"}
    hits, vhits = [], []
    for r in rows:
        t = r["text"].lower()
        # the bare word "gap" is matched case-sensitively so that the formula GaP does not count as a mention
        if any(re.search(r"\b" + re.escape(n) + r"\b", t) for n in names) or (gap and re.search(r"\b(gap|Gap|GAP)\b", r["text"])): hits.append(r["id"])
        v = (values or {}).get(r["id"])
        if v is not None:
            nums = [float(x) for x in re.findall(r"-?\d+\.\d+|-?\d+", r["text"])]
            if any(abs(x - v) < 0.005 for x in nums): vhits.append(r["id"])
    return {"rows": len(rows), "mention_target": len(hits), "contain_target_value": len(vhits), "examples": (hits + vhits)[:5], "clean": not hits and not vhits,
            "note": "also remove properties computed together with the target (e.g. DFT gaps from the same calculation, electronic structure flags such as 'metallic')"}


def lengths(rows, max_tokens=512):
    est = [int(len(re.findall(r"\w+|[^\w\s]", r["text"])) * 1.3) for r in rows]
    return {"rows": len(rows), "est_tokens_max": max(est), "est_tokens_mean": round(sum(est) / len(est), 1), "over_limit": sum(e > max_tokens for e in est), "limit": max_tokens,
            "note": "estimate only (1.3 word-pieces per word/symbol); run the real tokenizer before training"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("describe"); s.add_argument("cif"); s.add_argument("--extra", action="append", default=[])
    s = sub.add_parser("table"); s.add_argument("folder"); s.add_argument("--out", required=True); s.add_argument("--props"); s.add_argument("--id", default="id")
    s = sub.add_parser("leak"); s.add_argument("csv"); s.add_argument("--target", required=True); s.add_argument("--values"); s.add_argument("--id", default="id")
    s = sub.add_parser("lengths"); s.add_argument("csv"); s.add_argument("--max-tokens", type=int, default=512)
    a = ap.parse_args()
    if a.cmd == "describe": o = describe(a.cif, dict(x.split("=", 1) for x in a.extra))
    elif a.cmd == "table":
        rows = table(a.folder, a.props, a.id)
        with open(a.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["id", "text", "space_group_number", "crystal_system"], extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(rows)
        o = {"rows": len(rows), "out": a.out, "example": rows[0]["text"], "space_group_unknown": sum(r["space_group_number"] is None for r in rows)}
    elif a.cmd == "leak":
        rows = list(csv.DictReader(open(a.csv))); vals = None
        if a.values: vals = {r[a.id]: float(r[a.target]) for r in csv.DictReader(open(a.values))}
        o = leak(rows, a.target, vals)
    else: o = lengths(list(csv.DictReader(open(a.csv))), a.max_tokens)
    print(json.dumps(o, indent=1))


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
