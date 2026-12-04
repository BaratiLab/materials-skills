"""The suite hangs together: every skill has a place in a pipeline flow or on the trust ladder, every SKILL.md says
where it fits (generated from the pipeline, so it cannot drift), and the README shows the same flows and ladder.
Run: python tests/test_coherence.py   (standard library only)"""
import os, re, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "skills", "materials-pipeline", "scripts"))
import pipeline as P
ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1

skills = sorted(d for d in os.listdir(os.path.join(ROOT, "skills")) if os.path.isfile(os.path.join(ROOT, "skills", d, "SKILL.md")))
placed = {k for m in P.FLOWS.values() for _, ks, _, _ in m for k in ks} | {k for _, ks, _ in P.CHECKS for k in ks} | {"materials-pipeline"}
check("every skill sits in a flow or on the trust ladder", set(skills) <= placed)
r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_fit_sections.py"), "--check"], capture_output=True, text=True)
check("every SKILL.md has a current 'Where this fits' section", r.returncode == 0)
readme = open(os.path.join(ROOT, "README.md")).read()
for flow, stages in P.FLOWS.items():
    check(f"README shows the {flow} flow as the pipeline defines it", f"{flow:10s} " + " -> ".join(s[0] for s in stages) in readme)
for rung, ks, _ in P.CHECKS:
    check(f"README ladder lists the {rung} rung with its skills", re.search(rf"^{re.escape(rung)}\s+{re.escape(', '.join(ks))}$", readme, re.M) is not None)
listed = re.findall(r'<td><a href="skills/([a-z0-9-]+)"><b>', readme)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from skill_groups import GROUPS, heading
check("the shared groups hold every skill exactly once", sorted(k for g in GROUPS for k in g[3]) == skills)
heads = re.findall(r"^### (.+)$", readme[readme.index("## What's inside"):readme.index("## Install")], re.M)
check("README groups follow tools/skill_groups.py, in order", heads == [heading(h, t) for h, t, _, _ in GROUPS])
check("README tables list the skills in the group order", listed == [k for g in GROUPS for k in g[3]])
for page in ("README.md", os.path.join("docs", "index.md")):
    text = open(os.path.join(ROOT, page)).read()
    check(f"{page}: each group heading is followed by the shared group blurb", all(f"### {heading(h, t)}\n\n{blurb}\n" in text for h, t, blurb, _ in GROUPS))
check("README skill tables list each skill exactly once", sorted(listed) == skills)
print(f"\n{ok} coherence checks passed")
