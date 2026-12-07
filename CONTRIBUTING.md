# Writing a new skill

A skill is a folder with a `SKILL.md`. The agent sees only the `name` and `description` until the task matches; then it reads the body, and only then the scripts and references the body points to. Write for that loading order.

## 1. Pick a good skill

A skill is worth writing when **all three** are true:

- The task repeats (you'd explain it to a new grad student the same way every time).
- There's a right way to do it that a general model gets subtly wrong (unit slips, wrong lattice or cell conventions, skipped leakage check).
- The output is checkable (a number, a file, a pass/fail list).

## 2. Scaffold

```bash
cp -r _template skills/my-new-skill   # then delete the `metadata: internal` lines
# or
npx skills init skills/my-new-skill
```

## 3. Write the frontmatter — this is the trigger

```yaml
---
name: my-new-skill            # kebab-case, matches the folder name
description: Sizes X for Y. Use when the user asks to ..., mentions ..., or uploads ....
---
```

The description decides whether the skill fires. Put the *when* in it: task verbs, domain nouns, file types. Keep it under ~300 characters.

## 4. Write the body

- **Workflow first**: numbered steps the agent follows.
- **Push determinism into `scripts/`**: anything numeric goes in Python the agent runs, not in mental math.
- **Push long tables into `references/`**: tell the agent which file to read and when.
- **State the checks**: what must be verified before the answer goes out (units, numbering, leakage, a baseline to beat).
- **Show the output format**: a short example of what "done" looks like.
- Keep `SKILL.md` under ~500 lines.

## 5. Give it a place

Every skill either runs a stage of a discovery flow or checks a rung of the trust ladder, or both.
1. Add it to `FLOWS` (a discovery flow, or the `simulator` flow) or `CHECKS` in `skills/materials-pipeline/scripts/pipeline.py`. If it fills a stage, name the column it emits as that stage's required column.
2. Run `python tools/make_fit_sections.py`. This writes the "Where this fits" section of every SKILL.md.

`tests/test_coherence.py` fails until both steps are done.

## 6. Test

```bash
npx skills add ./ --skill my-new-skill -a claude-code   # install locally
python skills/my-new-skill/scripts/*.py --help        # scripts run standalone
```

Then try 3 prompts: one obvious, one phrased oddly, one that should *not* trigger the skill. Fix the description until all three behave.

## 7. Submit

Open a PR. Add a row to the README table for its group (Discover or Trust), with the paper link if the skill packages a paper, and run `python tests/run_all.py`.
