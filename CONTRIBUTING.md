# Contributing

A skill here is a pointer to a tool that is already published. Do not add scientific code, datasets or tools written for this repository. The only script a skill carries is `scripts/setup.sh`, which downloads the authors' repository and the public model files its README points to.

## Criteria

- The tool has a public repository.
- It has a published paper or stated preprint. If the README does not cite one, say how the paper was matched, or leave it out.
- Every statement on the page comes from the README or the paper. No claims about results, speed or accuracy beyond those sources.

## Steps

1. Copy the template: `cp -r _template skills/my-new-skill`, then delete the `metadata: internal` lines.
2. Fill in the front matter (`name` matches the folder; `description` says what the tool does and when to use it).
3. Fill in Source, Setup, Usage and Limitations from the README. Copy commands exactly and record the date you read it.
4. Edit `scripts/setup.sh`: set `NAME`, `REPO_URL` and `COMMIT` (the full SHA you read the README at), and record the same commit under Source. Add model downloads only for files the README names and that are publicly hosted; say what the script does not fetch under "Also needed".
5. Add the skill's page to the documentation site: copy `_template/docs-page.md` to `docs/skills/my-new-skill.md` and keep it identical in content to the `SKILL.md`.
6. Add the skill to the tables in the README and `docs/skills/index.md`.
7. Open a pull request with the repository link so a reviewer can check the page against the README.
