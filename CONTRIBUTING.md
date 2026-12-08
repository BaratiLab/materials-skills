# Contributing

A skill here is a pointer to a tool that is already published. Do not add scripts, datasets or tools written for this repository.

## 1. Pick a tool

Add a skill only when the tool has a public repository and a published paper (or a stated preprint). If the paper cannot be confirmed from the README, say so on the page.

## 2. Scaffold

```bash
cp -r _template skills/my-new-skill   # then delete the `metadata: internal` lines
```

## 3. Fill in the page

- Front matter: `name` (kebab-case, matches the folder) and `description` (what the tool does, plus when to use it).
- Source: repository URL, licence as GitHub reports it, and the paper.
- Setup and run: commands copied from the repository's README, plus any caveats it states (GPU, licences, checkpoints on request, early-development status).
- No claim about results that the repository or paper does not make.

## 4. Open a pull request

Include the repository link so a reviewer can check the page against the README.
