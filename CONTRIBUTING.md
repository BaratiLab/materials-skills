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

3. Write `docs/tutorials/<skill>.md`: run every command in it and paste the real output. Use real inputs (this repository's experiment outputs, a public dataset downloaded when the commands run, or a simulation an `experiments/` script runs) and say where they come from; hand-written example files must be labelled as such before step 1 (see `docs/tutorials/data/README.md`). Tutorials start from recorded input files; an `experiments/` script is an example producer of those files and is linked as a pointer, never required to follow the tutorial. Add the skill's input and fixed column names to `TEXT` in `tools/make_own_data_sections.py`, then run it: it appends the "Use your own data" section, which `tests/test_coherence.py` checks.

`tests/test_coherence.py` fails until the steps are done.

## 6. Test

```bash
npx skills add ./ --skill my-new-skill -a claude-code   # install locally
python skills/my-new-skill/scripts/*.py --help        # scripts run standalone
```

Then try 3 prompts: one obvious, one phrased oddly, one that should *not* trigger the skill. Fix the description until all three behave.

## 7. Submit

The documentation site (`docs/`, theme Just the Docs) gets its navigation from `tools/make_site_nav.py`: after adding a tutorial or changing `tools/skill_groups.py`, run it, and `python tests/run_all.py` fails if a page is out of date.

Open a PR. Add a row to the README table for its group (Discover or Trust), with the paper link if the skill packages a paper, add its tutorial to `docs/index.md`, and run `python tests/run_all.py`.

## Running the tests

```bash
python tests/run_all.py                      # every skill's tests, the end-to-end flow test, the coherence test and the CLI smoke test (exit 1 on failure)
python skills/<skill>/tests/test_*.py        # one skill
```

## Repo layout

```
skills/<skill-name>/
├── SKILL.md          # frontmatter (name, description) + instructions
├── scripts/          # deterministic code the agent runs
├── tests/            # runnable checks (small fixtures test plumbing, not chemistry)
└── references/       # tables and data loaded on demand (some skills)
_template/            # starter skill (ignored by the installer)
tests/                # run_all.py, test_flow.py (end-to-end), test_coherence.py (flows, ladder, README), smoke_cli.py
tools/                # skill_groups.py: the Discover and Trust groups, used by the README tests
                      # make_fit_sections.py: each SKILL.md's 'Where this fits' and the flow table in docs/use-cases.md
                      # scrub_paths.py: strips a run's working directory from recorded results (the experiments call it)
                      # make_elements.py: regenerates the element table in references/ from pymatgen
experiments/          # shell scripts that run the real experiments with the skills' commands
docs/                 # website: use cases, tutorials, videos, icons, figures, recorded results, media (GitHub Pages)
```
