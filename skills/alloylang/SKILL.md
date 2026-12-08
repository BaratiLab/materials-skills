---
name: alloylang
description: A typed alloy language, evidence-linked patent extraction, a mixed symbolic and numerical tokenizer and a PyTorch encoder with masked-language pretraining objectives. Use when the user is building an alloy language model or extracting alloy data from patents. This skill points to the published tool at https://github.com/BaratiLab/AlloyLang; it does not reimplement it.
---

# alloylang

A typed alloy language, evidence-linked patent extraction, a mixed symbolic and numerical tokenizer and a PyTorch encoder with masked-language pretraining objectives.

## Source

- Code: <https://github.com/BaratiLab/AlloyLang>
- Licence: NOASSERTION on GitHub (check the repository)
- Paper: [AlloyLang: alloy language, patent data curation and foundation-model pretraining](https://github.com/BaratiLab/AlloyLang)

## When to use

Use this when the user is building an alloy language model or extracting alloy data from patents.

## Setup (from the repository README)

Python 3.10+:
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[pretrain,patents]'
```

Start with `docs/STUDENT_HANDOFF.md` and its quickstart.

## Caveats

- The README states there are no scientifically validated pretrained weights in the repository yet.

## Agent guidance

- Clone and run the published tool as described above; follow the repository README over this page if they differ.
- Do not write substitute scripts for the tool. If it cannot run here (GPU, licence, checkpoints), say so and give the user the commands.
- Report results as the tool outputs them, and cite the paper.
