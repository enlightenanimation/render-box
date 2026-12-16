# Keep template variables out of reflective prompt rewrites

Method · `method:keep-template-variables-out-of-reflective-prompt-rewrites`

When a reflection model rewrites a prompt, scope it to the instruction message and state that template variables must stay, or it inlines one dataset row in place of the variable.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/apps/opik-python-backend/tests/unit/test_studio_optimize_prompts.py
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: GEPA variable inlining, optimize system role only, prompt variable contract

## When to use

Automatic prompt optimisation over a prompt whose messages contain {variables}.

## Decide

Optimise only the system message by default; when the variable-bearing message must change, add an explicit variable contract to the reflection prompt.

## Inputs

Chat prompt with system and user messages, variable names, reflection prompt template.

## Method

Default the optimisable roles to system; leave user messages holding variables untouched; extend the reflection template with a block saying each variable must appear unchanged and factual detail goes in surrounding text; reject candidates missing any variable.

## Expected artifact

Optimised prompts that still render for every dataset row.

## Check

Every candidate contains the same variable set as the seed; render it against several rows.

## Failure clue

Candidate prompts quoting one example answer, missing a variable, or scoring well only on the row they copied.

## Provenance

comet-ml/opik @a9184e21 sdks/opik_optimizer/src/opik_optimizer/algorithms/gepa_optimizer/prompts.py; utils/prompt_roles.py; apps/opik-python-backend/tests/unit/test_studio_optimize_prompts.py

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:keep-template-variables-out-of-reflective-prompt-rewrites provenance names 'comet ml opik'
