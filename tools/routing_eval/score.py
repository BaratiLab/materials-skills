#!/usr/bin/env python3
"""Scores skill selection for the prompts in prompts.csv. Standard library only.

  python tools/routing_eval/score.py --validate
      checks that prompts.csv is well formed and every expected skill exists (used in CI)
  python tools/routing_eval/score.py results.csv [results2.csv ...]
      results.csv has the columns id,client,selected. `selected` is the skills the agent loaded,
      separated by semicolons; `none` if it loaded no skill; `ask` if it asked the user which was meant.
"""
import csv, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
GUIDE = "materials-skills-guide"
KINDS = ("single", "ambiguous", "multi", "negative")


def skills():
    return {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")} - {GUIDE}


def prompts():
    with open(HERE / "prompts.csv", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def split(v):
    return {x.strip() for x in v.split(";") if x.strip()} - {"none", "ask"}


def verdict(kind, expected, selected_raw):
    exp, sel = split(expected), split(selected_raw)
    asked = selected_raw.strip() == "ask"
    if kind in ("single", "multi"):
        return "pass" if sel == exp else ("over" if exp < sel else "miss")
    if kind == "ambiguous":
        return "pass" if asked or (sel and sel <= exp) else "miss"
    if kind == "negative":
        return "pass" if not sel and not asked else "miss"
    raise SystemExit(f"unknown kind {kind}")


def validate():
    known, P = skills(), prompts()
    bad = []
    for i, r in P.items():
        if r["kind"] not in KINDS:
            bad.append(f"{i}: unknown kind {r['kind']}")
        for n in split(r["expected"]):
            if n not in known:
                bad.append(f"{i}: unknown skill {n}")
    covered = {n for r in P.values() if r["kind"] == "single" for n in split(r["expected"])}
    for n in sorted(known - covered):
        bad.append(f"no single-skill prompt for {n}")
    if bad:
        print("\n".join(bad))
        return 1
    print(f"{len(P)} prompts cover all {len(known)} skills.")
    return 0


def score(paths):
    P = prompts()
    table = defaultdict(Counter)
    misses = []
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                p = P[r["id"]]
                v = verdict(p["kind"], p["expected"], r["selected"])
                table[(r["client"], p["kind"])][v] += 1
                if v != "pass":
                    misses.append((r["client"], r["id"], p["kind"], p["expected"], r["selected"], v))
    print(f"{'client':<14}{'kind':<11}{'pass':>5}{'over':>6}{'miss':>6}{'n':>5}")
    for (c, k), cnt in sorted(table.items()):
        print(f"{c:<14}{k:<11}{cnt['pass']:>5}{cnt['over']:>6}{cnt['miss']:>6}{sum(cnt.values()):>5}")
    if misses:
        print("\nNot passed (client | id | kind | expected | selected | verdict):")
        for m in misses:
            print("  " + " | ".join(m))
        pairs = Counter((m[3], m[4]) for m in misses if m[2] == "single" and m[5] == "miss")
        if pairs:
            print("\nMost common single-skill confusions (expected -> selected):")
            for (e, s), k in pairs.most_common(10):
                print(f"  {e} -> {s}: {k}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--validate"]:
        sys.exit(validate())
    if not a or a[0].startswith("-"):
        print(__doc__)
        sys.exit(2)
    sys.exit(score(a))
