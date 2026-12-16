# Judge instruction following one rubric item at a time

Method · `method:judge-instruction-following-one-rubric-item-at-a-time`

Split an instruction-following check into separate rubric questions and ask the judge each one with the full conversation, getting a JSON verdict per item instead of one holistic score.

- Source: https://github.com/open-compass/opencompass/blob/1c373835e256ad7e8ae88018ec44de166eb55569/opencompass/configs/datasets/advancedIF/advancedIF_rawprompt_per_rubric_gen.py
- First published 2023-06-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/open-compass/opencompass)
- Also called: AdvancedIF, per-rubric judge, rubric decomposition

## When to use

A prompt carries several explicit constraints (format, content, persona, counter-intuitive instructions) and a single score hides which failed.

## Decide

One judge call per rubric item with a yes/no decision; aggregate as the share of satisfied items and the share of fully satisfied prompts.

## Inputs

Conversation history, last user turn, the response, a list of rubric questions.

## Method

For each rubric item, show the judge the conversation, the latest request, the response and that one rubric, and ask for a JSON object with a short check and a YES/NO decision. Add few-shot examples for system-prompt steering cases. Aggregate per item, per prompt (all items YES), and per instruction category.

## Expected artifact

Per-rubric JSON verdicts and category-level pass rates.

## Check

Compare per-item verdicts against a small human-labelled set; check JSON parse rate.

## Failure clue

Judge answers the rubric from the response style rather than the content; one failing rubric is reported as a whole-prompt failure without saying which.

## Provenance

open-compass/opencompass configs/datasets/advancedIF/advancedIF_rawprompt_per_rubric_gen.py; InverseIFEval/InverseIFEval_rawprompt_gen.py

## Links

- part of [OpenCompass](../repo/open-compass--opencompass.md) (`repo:open-compass/opencompass`): method:judge-instruction-following-one-rubric-item-at-a-time provenance names 'open compass opencompass'
