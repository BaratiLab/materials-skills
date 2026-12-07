#!/usr/bin/env python3
"""Write the navigation front matter the documentation site (docs/_config.yml, theme Just the Docs) needs: one entry per page, the tutorials
grouped as in tools/skill_groups.py, plus the generated docs/tutorials.md and docs/groups/*.md parent pages.

  python tools/make_site_nav.py           rewrite the front matter
  python tools/make_site_nav.py --check   exit 1 if any page is out of date (used by the tests)
"""
import os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skill_groups import GROUPS, heading

DOCS = os.path.join(ROOT, "docs")
TOP = {"index.md": ("Home", 1, "permalink: /"), "use-your-own-data.md": ("Use your own data", 2, ""), "use-cases.md": ("Which skill do I need?", 4, ""),
       "results-and-limits.md": ("Results and limits", 5, ""), "dependencies.md": ("Dependencies", 6, ""), "videos.md": ("Video", 7, "")}
FM = re.compile(r"\A---\n.*?\n---\n\n?", re.S)


def front(title, order, extra=()):
    return "\n".join(["---", f'title: "{title}"', *extra, f"nav_order: {order}", "---", ""]) + "\n"


def slug(h): return re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")


def pages():
    """{path: full text} for every page this tool owns"""
    out = {}
    for name, (title, order, extra) in TOP.items():
        out[f"{name}"] = (front(title, order, [extra] if extra else []), None)
    out["tutorials.md"] = (front("Tutorials", 3, ["has_children: true", "permalink: /tutorials/"]),
                           "# Tutorials\n\nEvery skill has a step-by-step tutorial that runs its commands and shows the output. The tutorials are grouped like the skills: five **Discover** groups that find candidates and one **Trust** group that checks the simulations underneath the numbers.\n")
    for g, (half, title, blurb, skills) in enumerate(GROUPS):
        h = heading(half, title)
        body = f"# {h}\n\n{blurb}\n\n" + "\n".join(f"- [`{k}`](../tutorials/{k}.md)" for k in skills) + "\n"
        out[f"groups/{slug(h)}.md"] = (front(h, g + 1, ["parent: Tutorials", "has_children: true"]), body)
        for j, k in enumerate(skills):
            out[f"tutorials/{k}.md"] = (front(k, j + 1, [f'parent: "{h}"', "grand_parent: Tutorials"]), None)
    return out


def main():
    check = "--check" in sys.argv; bad = []
    for rel, (fm, body) in sorted(pages().items()):
        p = os.path.join(DOCS, rel)
        if body is None:
            old = open(p).read(); text = fm + FM.sub("", old, count=1)
        else: text = fm + body
        if not os.path.exists(p) or open(p).read() != text:
            bad.append(rel)
            if not check:
                os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(text)
    if check and bad: print("out of date:", ", ".join(bad)); sys.exit(1)
    print("site navigation is current" if check or not bad else f"updated {len(bad)} pages")


if __name__ == "__main__": main()
