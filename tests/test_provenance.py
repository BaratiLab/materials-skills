"""Provenance: every tutorial input and every published experiment input is classified, and a tutorial that runs on synthetic data says so up front.
Run: python tests/test_provenance.py   (standard library only)"""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1

data = os.path.join(ROOT, "docs", "tutorials", "data")
manifest = open(os.path.join(data, "README.md")).read()
rows = dict(re.findall(r"^\| `([a-z0-9-]+)/` \| ([^|]+?) \|", manifest, re.M))
dirs = sorted(d for d in os.listdir(data) if os.path.isdir(os.path.join(data, d)))
check("every tutorial data directory is classified in docs/tutorials/data/README.md", dirs == sorted(rows))
check("every kind is one of the three recognised", all(re.match(r"(synthetic|published|built by this repo)", k) for k in rows.values()))
for d, kind in sorted(rows.items()):
    if not kind.startswith("synthetic"): continue
    intro = open(os.path.join(ROOT, "docs", "tutorials", d + ".md")).read().split("\n## 1.")[0]
    check(f"the {d} tutorial says its inputs are synthetic before step 1", "synthetic" in intro.lower())
for d, kind in sorted(rows.items()):
    if kind.startswith("built by this repo"):
        intro = open(os.path.join(ROOT, "docs", "tutorials", d + ".md")).read().split("\n## 1.")[0]
        check(f"the {d} tutorial says its structures are built, not from a database", "idealised prototypes" in intro)
exp = os.path.join(ROOT, "experiments", "data"); readme = open(os.path.join(exp, "README.md")).read()
files = sorted(f for f in os.listdir(exp) if f != "README.md")
check("every published experiment input is listed with a source", all(f"`{f}`" in readme for f in files))
check("every listed experiment source is a URL", all(re.search(rf"`{re.escape(f)}` \|[^|]*https?://", readme) for f in files))
print(f"\n{ok} provenance checks passed")
