#!/usr/bin/env python3
"""Polymer property learning around TransPolymer: chemistry-aware tokens, '$'-joined input sequences, atom-rotation SMILES augmentation, polymer-grouped splits and fingerprint baselines.

  benchmarks python transpolymer.py benchmarks                                                       the ten TransPolymer fine-tuning sets: property, unit, source
  tokenize   python transpolymer.py tokenize "*CC(*)c1ccccc1"                                       TransPolymer's regex tokens, count, characters the vocabulary cannot represent
  summary    python transpolymer.py summary data.csv --smiles smiles --target value                rows, distinct polymers, repeats, token lengths against the 411-token block, target stats
  sequence   python transpolymer.py sequence data.csv --smiles smiles --desc temp --desc conc --target value --out seq.csv
                                                                                                    'SMILES$desc1$desc2' strings, copolymers as 'A.B' (--smiles2, --fraction)
  split      python transpolymer.py split data.csv --smiles smiles --k 5 --out folds.csv            k folds grouped by canonical polymer, with the leakage a random split would have
  augment    python transpolymer.py augment train.csv --smiles smiles --n 5 --out train_aug.csv     non-canonical SMILES by atom rotation (TransPolymer's method), training rows only
  audit      python transpolymer.py audit train.csv test.csv --smiles smiles                        polymers of the test set that also occur in training (after canonicalisation)
  baseline   python transpolymer.py baseline data.csv --smiles smiles --target value [--desc temp] --k 5
                                                                                                    mean, ridge and k-NN on Morgan count fingerprints with polymer-grouped folds

`tokenize`, `benchmarks` and `sequence` use the standard library; the rest need RDKit (and numpy for `baseline`).
"""
import argparse, csv, json, math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Regular expression of TransPolymer's PolymerSmilesTokenization (ChangwenXu98/TransPolymer): numbers, brackets, a fixed element list, bonds, '*', '.', '$' and '|'.
TOKEN_RE = re.compile(r"(\-?[0-9]+\.?[0-9]*|\[|\]|SELF|Li|Be|Na|Mg|Al|K|Ca|Co|Zn|Ga|Ge|As|Se|Sn|Te|N|O|P|H|I|b|c|n|o|s|p|Br?|Cl?|Fe?|Ni?|Si?|\||\(|\)|\^|=|#|-|\+|\\|\/|@|\*|\.|\%|\$)")
BLOCK = 411                 # TransPolymer's max sequence length after tokenisation (config_finetune.yaml)
SPECIAL = 2                 # <s> and </s>


def tokenize(text):
    toks, covered, pos = [], [], 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos: covered.append(text[pos:m.start()])
        toks.append(m.group(0)); pos = m.end()
    if pos < len(text): covered.append(text[pos:])
    lost = [c for c in covered if c]
    # elements outside the list split into wrong tokens: [Pt] -> '[', 'P', 't'(lost), ']'
    brackets = re.findall(r"\[([^\]]+)\]", text); odd = sorted({b for b in brackets if "".join(TOKEN_RE.findall(b)) != b})
    return {"tokens": toks, "n_tokens": len(toks), "n_with_special": len(toks) + SPECIAL, "fits_block_411": len(toks) + SPECIAL <= BLOCK, "dropped_characters": lost,
            "bracket_atoms_not_in_vocabulary": odd, "lossless": not lost}


def canon(smiles):
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")
    m = Chem.MolFromSmiles(smiles)
    return Chem.MolToSmiles(m) if m is not None else None


def rows_of(path, col):
    rows = list(csv.DictReader(open(path)))
    if not rows: raise ValueError(f"empty CSV {path}")
    if col not in rows[0]: raise ValueError(f"column '{col}' not in {path}; columns are {', '.join(rows[0])}")
    return rows


def wcsv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n"); w.writeheader(); w.writerows(rows)


def sequences(rows, smiles, desc=(), smiles2=None, fraction=None):
    """TransPolymer's combine_smiles + combine_columns: copolymer units joined by '.', then descriptors appended with '$'."""
    out = []
    for r in rows:
        s = r[smiles].strip()
        if smiles2 and r.get(smiles2, "").strip() and (fraction is None or float(r.get(fraction) or 100) != 100.0): s = s + "." + r[smiles2].strip()
        for d in desc:
            if d not in r: raise ValueError(f"descriptor column '{d}' missing")
            s += "$" + str(r[d]).strip()
        t = tokenize(s); out.append({**r, "sequence": s, "n_tokens": t["n_with_special"], "fits_block": int(t["fits_block_411"]), "lossless": int(t["lossless"])})
    return out


def summary(rows, smiles, target=None):
    can = [canon(r[smiles]) for r in rows]; bad = sum(c is None for c in can); groups = {}
    for c in can:
        if c: groups[c] = groups.get(c, 0) + 1
    lens = [tokenize(r[smiles])["n_with_special"] for r in rows]; lossy = sum(not tokenize(r[smiles])["lossless"] for r in rows)
    o = {"rows": len(rows), "invalid_smiles": bad, "distinct_polymers": len(groups), "rows_per_polymer_max": max(groups.values()) if groups else 0,
         "polymers_with_repeats": sum(v > 1 for v in groups.values()), "tokens_max": max(lens), "tokens_mean": round(sum(lens) / len(lens), 1), "rows_over_block_411": sum(l > BLOCK for l in lens),
         "rows_with_untokenizable_characters": lossy}
    if target:
        y = [float(r[target]) for r in rows if r.get(target, "") not in ("", None)]
        if y: m = sum(y) / len(y); o["target"] = {"n": len(y), "mean": round(m, 4), "std": round(math.sqrt(sum((v - m) ** 2 for v in y) / len(y)), 4), "min": min(y), "max": max(y),
                                                  "mean_baseline_mae": round(sum(abs(v - m) for v in y) / len(y), 4)}
    if o["polymers_with_repeats"]: o["warning"] = "the same polymer occurs in several rows: split by polymer (`split`), or a random split leaks"
    return o


def grouped_folds(rows, smiles, k, seed=0):
    can = [canon(r[smiles]) or r[smiles] for r in rows]; uniq = sorted(set(can)); random.Random(seed).shuffle(uniq)
    if len(uniq) < k: raise ValueError(f"only {len(uniq)} distinct polymers for {k} folds")
    f = {u: i % k for i, u in enumerate(uniq)}
    return [f[c] for c in can], can


def split(rows, smiles, k=5, seed=0):
    fold, can = grouped_folds(rows, smiles, k, seed)
    rnd = list(range(len(rows))); random.Random(seed).shuffle(rnd); rfold = [0] * len(rows)
    for i, j in enumerate(rnd): rfold[j] = i % k
    leak = 0
    for f in range(k):
        train = {can[i] for i in range(len(rows)) if rfold[i] != f}; leak += sum(1 for i in range(len(rows)) if rfold[i] == f and can[i] in train)
    out = [{**r, "polymer": c, "fold": fo} for r, c, fo in zip(rows, can, fold)]
    return out, {"k": k, "rows": len(rows), "distinct_polymers": len(set(can)), "fold_sizes": [fold.count(f) for f in range(k)],
                 "random_split_leaky_test_rows": leak, "random_split_leaky_fraction": round(leak / len(rows), 4),
                 "note": "augment only the training folds, after splitting; augmenting first puts rotations of a test polymer into training"}


def rotations(smiles, n=None, seed=0):
    """TransPolymer's generate_smiles: renumber atoms by rotating the index list, write non-canonical SMILES, keep the first and up to n-1 others, de-duplicated."""
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")
    m = Chem.MolFromSmiles(smiles)
    if m is None: raise ValueError(f"invalid SMILES '{smiles}'")
    idx = list(range(m.GetNumAtoms())); seen = []
    for r in range(len(idx)):
        s = Chem.MolToSmiles(Chem.RenumberAtoms(m, idx[r:] + idx[:r]), canonical=False)
        if s not in seen: seen.append(s)
    first, rest = seen[0], seen[1:]; random.Random(seed).shuffle(rest)
    return [first] + (rest if n is None else rest[:max(0, n - 1)])


def augment(rows, smiles, n=5, seed=0):
    out = []
    for i, r in enumerate(rows):
        c = canon(r[smiles])
        if c is None: continue
        for j, s in enumerate(rotations(r[smiles], n, seed + i)): out.append({**r, smiles: s, "polymer": c, "aug_index": j})
    return out


def audit(train, test, smiles):
    tr = {canon(r[smiles]) for r in train} - {None}; te = [canon(r[smiles]) for r in test]
    shared = sorted({c for c in te if c in tr})
    return {"train_polymers": len(tr), "test_rows": len(te), "test_rows_with_polymer_in_train": sum(c in tr for c in te), "shared_polymers": len(shared), "examples": shared[:5],
            "clean": not shared}


def fingerprints(rows, smiles, desc=(), nbits=1024, radius=2):
    import numpy as np
    from rdkit import Chem
    from rdkit.Chem import rdFingerprintGenerator
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=radius, fpSize=nbits); X = []
    for r in rows:
        parts = [Chem.MolFromSmiles(p) for p in r[smiles].split(".")]
        if any(p is None for p in parts): raise ValueError(f"invalid SMILES '{r[smiles]}'")
        v = sum(np.array(gen.GetCountFingerprintAsNumPy(p), float) for p in parts)
        X.append(np.concatenate([v, [float(r[d]) for d in desc]]))
    return np.array(X)


def baseline(rows, smiles, target, desc=(), k=5, seed=0):
    import numpy as np
    rows = [r for r in rows if r.get(target, "") not in ("", None)]
    X = fingerprints(rows, smiles, desc); y = np.array([float(r[target]) for r in rows]); fold = np.array(grouped_folds(rows, smiles, k, seed)[0]); res = {}
    for model in ("mean", "ridge", "knn"):
        p = np.zeros(len(y))
        for f in range(k):
            te = fold == f; Xtr, ytr, Xte = X[~te], y[~te], X[te]
            if model == "mean": p[te] = ytr.mean(); continue
            mu, sd = Xtr.mean(0), Xtr.std(0); sd[sd == 0] = 1; A, B = (Xtr - mu) / sd, (Xte - mu) / sd
            with np.errstate(all="ignore"):
                if model == "ridge": p[te] = B @ np.linalg.solve(A.T @ A + 10.0 * np.eye(A.shape[1]), A.T @ (ytr - ytr.mean())) + ytr.mean()
                else: d = ((B[:, None, :] - A[None, :, :]) ** 2).sum(-1); p[te] = ytr[np.argsort(d, 1)[:, :min(5, len(A))]].mean(1)
        e = np.abs(p - y); ss = ((y - y.mean()) ** 2).sum()
        res[model] = {"mae": round(float(e.mean()), 4), "rmse": round(float(np.sqrt((e ** 2).mean())), 4), "r2": round(float(1 - ((p - y) ** 2).sum() / ss), 4) if ss > 0 else None}
    best = min(("ridge", "knn"), key=lambda m: res[m]["mae"])
    return {"target": target, "rows": len(y), "folds": k, "grouping": "canonical polymer", "features": f"Morgan counts r=2, 1024 bits{' + ' + ', '.join(desc) if desc else ''}", "cv": res,
            "best": best, "beats_mean": res[best]["mae"] < res["mean"]["mae"], "note": "TransPolymer must beat these on the same folds; report R2 and RMSE as the paper does"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("benchmarks")
    s = sub.add_parser("tokenize"); s.add_argument("text")
    s = sub.add_parser("summary"); s.add_argument("csv"); s.add_argument("--smiles", default="smiles"); s.add_argument("--target")
    s = sub.add_parser("sequence"); s.add_argument("csv"); s.add_argument("--smiles", default="smiles"); s.add_argument("--desc", action="append", default=[]); s.add_argument("--smiles2"); s.add_argument("--fraction"); s.add_argument("--target"); s.add_argument("--out", required=True)
    s = sub.add_parser("split"); s.add_argument("csv"); s.add_argument("--smiles", default="smiles"); s.add_argument("--k", type=int, default=5); s.add_argument("--seed", type=int, default=0); s.add_argument("--out", required=True)
    s = sub.add_parser("augment"); s.add_argument("csv"); s.add_argument("--smiles", default="smiles"); s.add_argument("--n", type=int, default=5); s.add_argument("--seed", type=int, default=0); s.add_argument("--out", required=True)
    s = sub.add_parser("audit"); s.add_argument("train"); s.add_argument("test"); s.add_argument("--smiles", default="smiles")
    s = sub.add_parser("baseline"); s.add_argument("csv"); s.add_argument("--smiles", default="smiles"); s.add_argument("--target", required=True); s.add_argument("--desc", action="append", default=[]); s.add_argument("--k", type=int, default=5); s.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    if a.cmd == "benchmarks": o = json.load(open(os.path.join(HERE, "..", "references", "benchmarks.json")))
    elif a.cmd == "tokenize": o = tokenize(a.text)
    elif a.cmd == "summary": o = summary(rows_of(a.csv, a.smiles), a.smiles, a.target)
    elif a.cmd == "sequence":
        out = sequences(rows_of(a.csv, a.smiles), a.smiles, a.desc, a.smiles2, a.fraction)
        if a.target: out = [{"sequence": r["sequence"], a.target: r[a.target], "n_tokens": r["n_tokens"], "fits_block": r["fits_block"], "lossless": r["lossless"]} for r in out]
        wcsv(a.out, out); o = {"rows": len(out), "over_block": sum(not r["fits_block"] for r in out), "lossy": sum(not r["lossless"] for r in out), "example": out[0]["sequence"], "out": a.out}
    elif a.cmd == "split": out, o = split(rows_of(a.csv, a.smiles), a.smiles, a.k, a.seed); wcsv(a.out, out); o["out"] = a.out
    elif a.cmd == "augment":
        rows = rows_of(a.csv, a.smiles); out = augment(rows, a.smiles, a.n, a.seed); wcsv(a.out, out); o = {"rows_in": len(rows), "rows_out": len(out), "max_per_polymer": a.n, "out": a.out}
    elif a.cmd == "audit": o = audit(rows_of(a.train, a.smiles), rows_of(a.test, a.smiles), a.smiles)
    else: o = baseline(rows_of(a.csv, a.smiles), a.smiles, a.target, a.desc, a.k, a.seed)
    print(json.dumps(o, indent=1))


def _columns_hint():
    """name the columns of any CSV given on the command line, so a wrong column name is easy to fix"""
    try:
        import os
        return "".join(f"\n  {a} has the columns: " + ", ".join(h.strip() for h in open(a).readline().strip().replace("\t", ",").split(",")) for a in sys.argv[1:] if a.lower().endswith((".csv", ".tsv")) and os.path.isfile(a))
    except Exception: return ""


if __name__ == "__main__":
    try: main()
    except ImportError as e: sys.exit(f"error: {e}; this command needs RDKit (pip install rdkit) and numpy")
    except (ValueError, OSError) as e: sys.exit(f"error: {e}" + (_columns_hint() if "column" in str(e) else ""))
    except KeyError as e: sys.exit(f"error: missing column, key or name {e} in the input{_columns_hint()}\n  if your column has another name, pass it with the skill's column flag (see --help)")
    except (IndexError, StopIteration, EOFError) as e: sys.exit(f"error: input is empty or malformed ({type(e).__name__}{': ' + str(e) if str(e) else ''})")
    except Exception as e:
        if type(e).__name__ in ("UnknownFileTypeError", "BadZipFile", "UnpicklingError"): sys.exit(f"error: cannot read the input file ({type(e).__name__}: {e})")
        raise
