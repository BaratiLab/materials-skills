# Contributing

A skill here is a pointer to a tool that is already published. Do not add scientific code, datasets or tools written for this repository. The only script a skill carries is `scripts/setup.sh`, which downloads the authors' repository and the public model files its README points to.

## Criteria

- The tool has a public repository.
- It has a published paper or stated preprint. If the README does not cite one, say how the paper was matched, or leave it out.
- Every statement on the page comes from the README or the paper. No claims about results, speed or accuracy beyond those sources.

## Steps

1. Copy the template: `cp -r _template skills/my-new-skill`, then replace the `internal: true` line in the front matter with the `group`, `order`, `tagline` and `venue` values (the description must stay in double quotes).
2. Fill in the front matter (`name` matches the folder; `description` says what the tool does and when to use it).
3. Fill in Source, Setup, Usage, Smallest run and Limitations from the README, and write two Example requests in plain language that do not name the skill. Copy commands exactly and record the date you read it.
4. Edit `scripts/setup.sh`: set `NAME`, `REPO_URL` and `COMMIT` (the full SHA you read the README at), and record the same commit under Source. Add model downloads only for files the README names and that are publicly hosted; say what the script does not fetch under "Also needed".
5. Add the skill to the "Which skill" list in `skills/materials-skills-guide/SKILL.md` (CI fails if the guide does not mention it), and add routing prompts for it to `tools/routing_eval/prompts.csv`. Then run `python tools/sync_docs.py`. It writes the skill's documentation page and updates the tables and the skill count in the README and the docs. Never edit those generated parts by hand; edit the `SKILL.md` and run the script again.
6. Open a pull request with the repository link so a reviewer can check the page against the README. CI runs `python tools/sync_docs.py --check` and fails if the docs are out of date.
