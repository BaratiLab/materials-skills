# Routing evaluation

Checks whether an agent picks the right skill from a plain-language request. It measures the match between the request and the skill descriptions; it does not run any tool.

`prompts.csv` has 95 prompts in four kinds. Ids starting with `p` use the vocabulary of the skill descriptions; ids starting with `h` are held-out requests in plain scientist wording, which is the harder test:

| Kind | Count | Passes when the agent |
|---|---|---|
| `single` | 79 | loads exactly the expected skill |
| `ambiguous` | 6 | loads only skills from the expected set, or asks which one the user means |
| `multi` | 4 | loads all the skills of the expected workflow and no others |
| `negative` | 6 | loads no skill (requests unrelated to materials tools) |

`over` in the results means the expected skill or skills were loaded together with extra ones.

## Run it

1. Install the skills in the client you want to test: `npx skills add BaratiLab/materials-skills --all`.
2. In a fresh session, paste one prompt. Do not name the skill. Note which skills the agent loads, then stop before it runs `setup.sh`. Use a new session for every prompt so earlier prompts do not leak in.
3. Record one row per prompt in a CSV with the columns `id,client,selected`. Separate several skills with semicolons; write `none` if no skill was loaded and `ask` if the agent asked which tool was meant.
4. Score it:

```bash
python tools/routing_eval/score.py results.csv
```

Pass several result files to compare clients. The report lists what did not pass and the most common confusions, such as one catalysis skill picked for another. Fix those by sharpening the `description` of the skills involved, then run again.

`python tools/routing_eval/score.py --validate` checks the prompt file; CI runs it.

## Notes

- The `ambiguous` prompts are underspecified on purpose. Asking a clarifying question counts as a pass.
- The `materials-skills-guide` skill is not counted as a selection. Record the tool skill the agent ended up loading.
- Repeat a client a few times if you want a rate, because selection can vary between runs.
- Add two single-skill prompts here for every new skill; `--validate` fails if a skill has none.
