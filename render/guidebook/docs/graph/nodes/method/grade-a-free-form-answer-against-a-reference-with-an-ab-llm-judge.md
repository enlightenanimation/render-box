# Grade a free-form answer against a reference with an A/B LLM judge

Method · `method:grade-a-free-form-answer-against-a-reference-with-an-ab-llm-judge`

Have a judge model compare only the candidate's final answer to a trusted reference and reply with a single letter (correct or incorrect, optionally not attempted), then parse that letter into accuracy.

- Source: https://github.com/open-compass/opencompass/blob/1c373835e256ad7e8ae88018ec44de166eb55569/opencompass/configs/datasets/HLE/hle_llmverify_rawprompt_gen_0970dd.py
- First published 2023-06-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/open-compass/opencompass)
- Also called: GRADER_TEMPLATE, LLM as judge, SimpleQA grader, answer equivalence judge, reference-based grading

## When to use

Answers vary in form (expressions, wording, multi-part) so exact match under-counts, and a reference answer exists.

## Decide

Use the judge only for equivalence against the reference, never to re-solve the question; use three classes when abstaining must be scored apart from wrong.

## Inputs

Question, reference answer, the model's full response, a judge model.

## Method

Write a grader prompt that states the reference is correct, tells the judge not to answer the question itself, lists equivalence rules (same meaning in other words, equivalent formulas, all items of multi-select or multi-blank must match, look at the boxed or final answer), and asks for exactly one letter. Fill it per sample, call the judge, map the letter with a strict post-processor, and count unparseable replies as wrong. For multi-answer problems ask for a JSON list of final answers and grade each.

## Expected artifact

Per-sample judge verdicts and an accuracy number, with the raw judge replies kept.

## Check

Spot-check judge verdicts against a hand-graded sample, and rerun with a second judge model on disagreements.

## Failure clue

Judge solves the problem itself and disagrees with the reference; verbose judge replies break the letter parser; judge rewards confident wrong answers.

## Provenance

open-compass/opencompass configs/datasets/HLE/hle_llmverify_rawprompt_gen_0970dd.py, SimpleQA/simpleqa_rawprompt_gen.py, atlas/atlas_val_rawprompt_gen_277bee.py

## Links

- part of [OpenCompass](../repo/open-compass--opencompass.md) (`repo:open-compass/opencompass`): method:grade-a-free-form-answer-against-a-reference-with-an-ab-llm-judge provenance names 'open compass opencompass'
- uses [JSON](../format/json.md) (`format:json`): method:grade-a-free-form-answer-against-a-reference-with-an-ab-llm-judge method names 'json'

## Linked from

- [Cascade a rule verifier into an LLM judge for rule failures](cascade-a-rule-verifier-into-an-llm-judge-for-rule-failures.md) (`method:cascade-a-rule-verifier-into-an-llm-judge-for-rule-failures`) uses this
