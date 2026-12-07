#!/usr/bin/env python3
"""Alloy composition descriptors and phase-formation rules (standard library only).

  descriptors  python alloy.py descriptors CoCrFeMnNi [--pairs pairs.json]     VEC, size mismatch, electronegativity spread, mixing entropy, Tm, density, rules
  screen       python alloy.py screen table.csv --col composition --out screened.csv [--pairs pairs.json]
  enumerate    python alloy.py enumerate Co Cr Fe Mn Ni Al --size 4 5 [--require Fe] [--rule fcc] [--top 20]     equimolar candidates from a palette
  rules        python alloy.py rules                                            thresholds and their sources

Descriptors need no interaction data. The mixing enthalpy and the Omega parameter need pair enthalpies, which this skill does not ship: pass --pairs with a JSON object
{"Co-Cr": -4, "Co-Fe": -1, ...} in kJ/mol (equiatomic binary values, for example Takeuchi and Inoue 2005) and they are computed as sum 4 H_ij c_i c_j.
Compositions are formulas with optional fractions: CoCrFeMnNi, Al0.5CoCrFeNi, Fe0.7Cr0.2Ni0.1 (atomic fractions are normalised).
"""
import argparse, csv, itertools, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EL = json.load(open(os.path.join(HERE, "..", "references", "elements.json")))
R_GAS = 8.314462618
RULES = {
    "delta_max_pct": (6.6, "atomic-size mismatch below ~6.6% for a solid solution (Zhang et al. 2008; Yang and Zhang 2012)"),
    "omega_min": (1.1, "Omega = Tm dS / |dH| >= 1.1 for a solid solution (Yang and Zhang 2012)"),
    "vec_fcc_min": (8.0, "VEC >= 8.0 favours single-phase fcc (Guo et al. 2011)"),
    "vec_bcc_max": (6.87, "VEC < 6.87 favours single-phase bcc (Guo et al. 2011)"),
    "dS_min_R": (1.5, "mixing entropy >= 1.5 R is the usual 'high-entropy' cut (Yeh 2004: N >= 5 equimolar); 1.0-1.5 R is 'medium entropy'"),
}


def parse(text):
    s = text.strip().replace(" ", ""); out = {}
    for m in re.finditer(r"([A-Z][a-z]?)(\d*\.?\d*)", s):
        el, n = m.group(1), m.group(2)
        if el not in EL: raise ValueError(f"unknown element '{el}' in '{text}'")
        out[el] = out.get(el, 0.0) + (float(n) if n else 1.0)
    if "".join(m.group(0) for m in re.finditer(r"([A-Z][a-z]?)(\d*\.?\d*)", s)) != s or not out: raise ValueError(f"cannot parse alloy '{text}'")
    if any(v <= 0 for v in out.values()): raise ValueError("fractions must be positive")
    t = sum(out.values()); return {k: v / t for k, v in out.items()}


def radius(e):
    r = EL[e]["r_metallic"] or EL[e]["r_atomic"]
    if r is None: raise ValueError(f"no radius for {e}")
    return r


def descriptors(comp, pairs=None):
    els = sorted(comp, key=lambda e: -comp[e]); c = comp
    vec = sum(c[e] * EL[e]["vec"] for e in els if EL[e]["vec"] is not None)
    if any(EL[e]["vec"] is None for e in els): raise ValueError("VEC unavailable for an element in this composition")
    rbar = sum(c[e] * radius(e) for e in els); delta = 100 * math.sqrt(sum(c[e] * (1 - radius(e) / rbar) ** 2 for e in els))
    xbar = sum(c[e] * EL[e]["X"] for e in els); dX = math.sqrt(sum(c[e] * (EL[e]["X"] - xbar) ** 2 for e in els))
    sR = -sum(c[e] * math.log(c[e]) for e in els)
    tm = sum(c[e] * EL[e]["melting_K"] for e in els)
    mbar = sum(c[e] * EL[e]["mass"] for e in els); vbar = sum(c[e] * EL[e]["mass"] / EL[e]["density_g_cm3"] for e in els)
    d = {"elements": len(els), "vec": round(vec, 3), "delta_pct": round(delta, 3), "dX": round(dX, 4), "dS_mix_R": round(sR, 4), "dS_mix_J_mol_K": round(sR * R_GAS, 3),
         "Tm_mix_K": round(tm, 1), "density_g_cm3": round(mbar / vbar, 3), "mean_atomic_mass": round(mbar, 3)}
    if pairs is not None:
        h = 0.0
        for a, b in itertools.combinations(els, 2):
            key = f"{a}-{b}" if f"{a}-{b}" in pairs else f"{b}-{a}"
            if key not in pairs: raise ValueError(f"pair enthalpy missing for {a}-{b}")
            h += 4 * pairs[key] * c[a] * c[b]
        d["dH_mix_kJ_mol"] = round(h, 3)
        d["omega"] = round(tm * sR * R_GAS / (abs(h) * 1000), 3) if abs(h) > 1e-9 else float("inf")
    d["rules"] = apply_rules(d)
    return d


def apply_rules(d):
    r = {"size_mismatch_ok": d["delta_pct"] <= RULES["delta_max_pct"][0]}
    v = d["vec"]
    r["vec_phase_hint"] = "fcc" if v >= RULES["vec_fcc_min"][0] else "bcc" if v < RULES["vec_bcc_max"][0] else "fcc+bcc mixture"
    if "omega" in d: r["omega_ok"] = d["omega"] >= RULES["omega_min"][0]
    r["entropy_class"] = "high" if d["dS_mix_R"] >= RULES["dS_min_R"][0] else "medium" if d["dS_mix_R"] >= 1.0 else "low"
    r["solid_solution_candidate"] = bool(r["size_mismatch_ok"] and (r.get("omega_ok", True)))
    return r


def load_pairs(path):
    if not path: return None
    p = json.load(open(path))
    if not isinstance(p, dict): raise ValueError("--pairs must be a JSON object of 'A-B': kJ/mol")
    return {k: float(v) for k, v in p.items() if not k.startswith("_")}


def enumerate_alloys(palette, sizes, require=(), rule=None, pairs=None, top=20):
    for e in palette:
        if e not in EL: raise ValueError(f"unknown element '{e}'")
    out = []
    for n in sizes:
        if n < 2 or n > len(palette): raise ValueError(f"size {n} needs 2 <= size <= {len(palette)}")
        for combo in itertools.combinations(palette, n):
            if not all(r in combo for r in require): continue
            comp = {e: 1 / n for e in combo}
            try: d = descriptors(comp, pairs)
            except ValueError: continue
            if rule == "fcc" and d["rules"]["vec_phase_hint"] != "fcc": continue
            if rule == "bcc" and d["rules"]["vec_phase_hint"] != "bcc": continue
            if rule == "ss" and not d["rules"]["solid_solution_candidate"]: continue
            out.append({"composition": "".join(combo), **{k: v for k, v in d.items() if k != "rules"}, "vec_phase_hint": d["rules"]["vec_phase_hint"], "size_mismatch_ok": d["rules"]["size_mismatch_ok"]})
    out.sort(key=lambda r: (not r["size_mismatch_ok"], r["delta_pct"]))
    return out[:top]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("descriptors"); s.add_argument("alloy"); s.add_argument("--pairs")
    s = sub.add_parser("screen"); s.add_argument("csv"); s.add_argument("--col", default="composition"); s.add_argument("--out", required=True); s.add_argument("--pairs")
    s = sub.add_parser("enumerate"); s.add_argument("palette", nargs="+"); s.add_argument("--size", nargs="+", type=int, default=[4, 5]); s.add_argument("--require", nargs="*", default=[]); s.add_argument("--rule", choices=["fcc", "bcc", "ss"]); s.add_argument("--pairs"); s.add_argument("--top", type=int, default=20); s.add_argument("--csv-out")
    sub.add_parser("rules")
    a = ap.parse_args()
    if a.cmd == "descriptors": print(json.dumps({"alloy": a.alloy, "fractions": {k: round(v, 4) for k, v in parse(a.alloy).items()}, **descriptors(parse(a.alloy), load_pairs(a.pairs))}, indent=1))
    elif a.cmd == "screen":
        pairs = load_pairs(a.pairs); rows = list(csv.DictReader(open(a.csv))); out = []; bad = 0
        for r in rows:
            try: d = descriptors(parse(r[a.col]), pairs)
            except (ValueError, KeyError): bad += 1; continue
            rl = d.pop("rules"); out.append({**r, **d, "vec_phase_hint": rl["vec_phase_hint"], "size_mismatch_ok": int(rl["size_mismatch_ok"]), "entropy_class": rl["entropy_class"], "solid_solution_candidate": int(rl["solid_solution_candidate"])})
        if not out: raise ValueError("no row could be read as an alloy composition")
        with open(a.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in out for k in r)), lineterminator="\n"); w.writeheader(); w.writerows(out)
        print(json.dumps({"rows": len(out), "unreadable": bad, "out": a.out}))
    elif a.cmd == "enumerate":
        rows = enumerate_alloys(a.palette, a.size, a.require, a.rule, load_pairs(a.pairs), a.top)
        if a.csv_out:
            with open(a.csv_out, "w", newline="") as f: w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
        for r in rows: print(f"{r['composition']:14s} VEC {r['vec']:5.2f} ({r['vec_phase_hint']:15s}) delta {r['delta_pct']:5.2f}%  dS {r['dS_mix_R']:.2f}R  Tm {r['Tm_mix_K']:.0f} K  rho {r['density_g_cm3']:.2f}")
        print(json.dumps({"shown": len(rows)}))
    else:
        for k, (v, why) in RULES.items(): print(f"{k:14s} {v:<6} {why}")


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
