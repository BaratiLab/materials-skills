# Contributing

A skill here is a pointer to a tool that is already published. Do not add scripts, datasets or tools written for this repository.

## Criteria

- The tool has a public repository.
- It has a published paper or stated preprint. If the README does not cite one, say how the paper was matched, or leave it out.
- Every statement on the page comes from the README or the paper. No claims about results, speed or accuracy beyond those sources.

## Steps

1. Copy the template: `cp -r _template skills/my-new-skill`, then delete the `metadata: internal` lines.
2. Fill in the front matter (`name` matches the folder; `description` says what the tool does and when to use it).
3. Fill in Source, Setup, Usage and Limitations from the README. Copy commands exactly and record the date you read it.
4. Edit `scripts/setup.sh`: set `NAME`, `REPO_URL` and `COMMIT` (the full SHA you read the README at), and record the same commit under Source.
5. Add the skill to the README and docs tables.
6. Open a pull request with the repository link so a reviewer can check the page against the README.
