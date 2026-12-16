#!/usr/bin/env python3
"""Keep the documentation in step with the skills.

The files in skills/<name>/SKILL.md are the source of truth. This script regenerates, from them:

  - docs/skills/<name>.md        one documentation page per skill
  - docs/skills/index.md         the grouped skills table (between the markers)
  - README.md                    the grouped skills table (between the markers) and the skill count
  - docs/index.md, docs/img/banner.svg   the skill count

Usage:
  python tools/sync_docs.py            rewrite the generated files
  python tools/sync_docs.py --check    change nothing; exit 1 if anything is out of date (used in CI)

Standard library only.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "BaratiLab/materials-skills"
GH = f"https://github.com/{REPO}"
START, END = "<!-- skills-table:start -->", "<!-- skills-table:end -->"


def value(v):
    v = v.strip()
    return json.loads(v) if v.startswith('"') else v


def parse(path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not m:
        raise SystemExit(f"{path}: missing front matter")
    fm, body = m.groups()
    top, meta, in_meta = {}, {}, False
    for line in fm.split("\n"):
        if line.startswith("metadata:"):
            in_meta = True
        elif in_meta and line.startswith("  "):
            k, v = line.strip().split(": ", 1)
            meta[k] = value(v)
        elif ": " in line:
            in_meta = False
            k, v = line.split(": ", 1)
            top[k] = value(v)
    name = top.get("name")
    if name != path.parent.name:
        raise SystemExit(f"{path}: name '{name}' does not match the folder '{path.parent.name}'")
    for key in ("group", "order", "tagline", "venue"):
        if key not in meta:
            raise SystemExit(f"{path}: metadata.{key} is missing")
    sections = {}
    parts = re.split(r"\n## ", "\n" + body)
    head = parts[0]
    for p in parts[1:]:
        title, _, rest = p.partition("\n")
        sections[title.strip()] = rest.strip("\n")
    head = head.strip()
    summary = head.split("\n", 2)[2].strip() if head.startswith("#") else head
    source = sections.get("Source", "")
    code = re.search(r"- Code: <(https://github.com/[^>]+)>", source)
    pin = re.search(r"- Pinned commit: `([0-9a-f]{40})` on `([^`]+)`", source)
    lic = re.search(r"- License: (.+)", source)
    paper = re.search(r"- Paper: \[(.+?)\]\((.+?)\)", source)
    read = re.search(r"- README read: (\d{4}-\d{2}-\d{2})", source)
    if not (code and pin and paper and read):
        raise SystemExit(f"{path}: the Source section is incomplete")
    return dict(name=name, meta=meta, summary=summary, sections=sections, url=code.group(1),
                repo=code.group(1).replace("https://github.com/", ""), sha=pin.group(1), branch=pin.group(2),
                license=lic.group(1).strip() if lic else "", paper=(paper.group(1), paper.group(2)), read=read.group(1))


def page(s):
    L = ["---", f"title: {s['name']}", "parent: Skills", f"nav_order: {s['meta']['order']}", "---", "",
         f"# {s['name']}", "", s["summary"], "",
         "| Field | Value |", "|---|---|", f"| Code | [{s['repo']}]({s['url']}) |",
         f"| Pinned commit | `{s['sha'][:12]}` on `{s['branch']}` |"]
    if s["license"]:
        L.append(f"| License | {s['license']} |")
    L += [f"| Paper | [{s['paper'][0]}]({s['paper'][1]}) |", f"| Group | {s['meta']['group']} |",
          f"| README read | {s['read']} |", ""]
    for title in ("When to use", "Example requests", "Get the tool", "Platform", "Also needed", "Setup", "Usage", "Smallest run", "Limitations"):
        if title in s["sections"]:
            L += [f"## {title}", "", s["sections"][title], ""]
    L += ["---", "",
          f"Commands are copied from the tool's README, without the clone step that the setup script performs, and were not executed by the maintainers of this repository. "
          f"Follow the [README]({s['url']}#readme) if it differs. Skill source: "
          f"[`skills/{s['name']}/SKILL.md`]({GH}/blob/main/skills/{s['name']}/SKILL.md).", ""]
    return "\n".join(L)


def table(skills, link):
    groups = []
    for s in skills:
        if s["meta"]["group"] not in groups:
            groups.append(s["meta"]["group"])
    out = []
    for g in groups:
        out += [f"### {g}", "", "| Skill | Description | Tool | Paper |", "|---|---|---|---|"]
        for s in skills:
            if s["meta"]["group"] == g:
                out.append(f"| [`{s['name']}`]({link(s)}) | {s['meta']['tagline']} | [{s['repo']}]({s['url']}) | "
                           f"[{s['meta']['venue']}]({s['paper'][1]}) |")
        out.append("")
    return "\n".join(out).rstrip("\n")


def between_markers(text, block, path):
    if START not in text or END not in text:
        raise SystemExit(f"{path}: the skills-table markers are missing")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    return f"{head}{START}\n\n{block}\n\n{END}{tail}"


GUIDE = "materials-skills-guide"   # routing skill: not counted, not listed in the tables


def build():
    skills = sorted((parse(p) for p in (ROOT / "skills").glob("*/SKILL.md") if p.parent.name != GUIDE),
                    key=lambda s: int(s["meta"]["order"]))
    n = len(skills)
    guide = ROOT / "skills" / GUIDE / "SKILL.md"
    if not guide.is_file():
        raise SystemExit(f"skills/{GUIDE}/SKILL.md is missing")
    for s in skills:
        if f"`{s['name']}`" not in guide.read_text():
            raise SystemExit(f"skills/{GUIDE}/SKILL.md does not mention the skill {s['name']}")
    orders = [int(s["meta"]["order"]) for s in skills]
    if orders != list(range(1, n + 1)):
        raise SystemExit(f"metadata.order must be 1..{n} with no gaps or repeats (found {orders})")
    seen = []
    for s in skills:
        g = s["meta"]["group"]
        if seen and g != seen[-1] and g in seen:
            raise SystemExit(f"skills of the group '{g}' must have consecutive order values")
        if not seen or g != seen[-1]:
            seen.append(g)
    for s in skills:
        if not (ROOT / "skills" / s["name"] / "scripts" / "setup.sh").is_file():
            raise SystemExit(f"skills/{s['name']}/scripts/setup.sh is missing")
    names = {s["name"] for s in skills}
    for path in (ROOT / "docs" / "workflows.md", ROOT / "README.md"):
        if path.is_file():
            for ref in re.findall(r"(?<![\w-])skills/([a-z0-9-]+)(?:\.html|/SKILL\.md)", path.read_text()):
                if ref not in names and ref != GUIDE:
                    raise SystemExit(f"{path.relative_to(ROOT)} links to a skill that does not exist: {ref}")
    out = {}
    for s in skills:
        out[ROOT / "docs" / "skills" / f"{s['name']}.md"] = page(s)
    for path, link in ((ROOT / "docs" / "skills" / "index.md", lambda s: f"{s['name']}.html"),
                       (ROOT / "README.md", lambda s: f"skills/{s['name']}/SKILL.md")):
        out[path] = between_markers(path.read_text(), table(skills, link), path)
    readme = out[ROOT / "README.md"]
    readme = re.sub(r"Materials Skills: \d+ Agent Skills", f"Materials Skills: {n} Agent Skills", readme)
    readme = re.sub(r"is a set of \d+ \[Agent Skills\]", f"is a set of {n} [Agent Skills]", readme)
    out[ROOT / "README.md"] = readme
    idx = ROOT / "docs" / "index.md"
    out[idx] = re.sub(r"is a set of \d+ \[Agent Skills\]", f"is a set of {n} [Agent Skills]", idx.read_text())
    banner = ROOT / "docs" / "img" / "banner.svg"
    out[banner] = re.sub(r"\b\d+ Agent Skills", f"{n} Agent Skills", banner.read_text())
    return out, {p.name for p in out if p.parent == ROOT / "docs" / "skills"}


def main():
    check = "--check" in sys.argv
    out, keep = build()
    stale = []
    for path, content in out.items():
        if not path.exists() or path.read_text() != content:
            stale.append(path)
            if not check:
                path.write_text(content)
    for p in (ROOT / "docs" / "skills").glob("*.md"):
        if p.name not in keep:
            stale.append(p)
            if not check:
                p.unlink()
    rel = [str(p.relative_to(ROOT)) for p in stale]
    if check:
        if rel:
            print("Out of date (run: python tools/sync_docs.py):\n  " + "\n  ".join(rel))
            return 1
        print(f"Docs are in sync with {len(out) - 4} skills.")
        return 0
    print(f"Updated {len(rel)} files." if rel else "Already in sync.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
