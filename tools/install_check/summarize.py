#!/usr/bin/env python3
"""Turns the per-skill result.json files into one Markdown table."""
import json
import sys
from pathlib import Path

rows = sorted((json.loads(p.read_text()) for p in Path(sys.argv[1]).rglob("result.json")), key=lambda r: r["skill"])
print("| Skill | Steps that passed | Steps that failed | Note |\n|---|---|---|---|")
for r in rows:
    pick = lambda status: ", ".join(n for n, s in r["steps"] if s == status)
    note = "; ".join(f"{n}: {s}" for n, s in r["steps"] if s not in ("ok", "FAIL", "skipped"))
    print(f"| `{r['skill']}` | {pick('ok')} | {pick('FAIL')} | {note} |")
print(f"\n{len(rows)} skills reported. CPU packages only: a pass means the tool installs and imports, not that it runs.")
