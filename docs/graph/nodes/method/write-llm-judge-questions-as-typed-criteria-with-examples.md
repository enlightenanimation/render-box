# Write LLM judge questions as typed criteria with examples

Method · `method:write-llm-judge-questions-as-typed-criteria-with-examples`

Specify each judge decision as a JSON question over a named state: instructions plus an enumerated criteria map whose values are concrete positive and negative example lists, so a cheap model returns one typed label.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/ai/src/judgment/question-file.ts
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: LLM classifier spec, typed judge

## When to use

A harness needs many small model decisions (stop detection, chart choice, memory relevance, title drift, UI target).

## Decide

One question per decision, closed label set, examples inside the criteria, no free text answer.

## Inputs

The state object, the decision, examples of each label.

## Method

Name the question; write instructions that say what the state holds and what to classify; give criteria as label to description-with-examples; call a judge helper that returns label per question id, optionally with images.

## Expected artifact

A reusable JSON judge file and typed answers.

## Check

Run the judge on held-out labelled states and measure agreement per label.

## Failure clue

Labels overlap so the judge flips between them; examples leak the test cases.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/judge/

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:write-llm-judge-questions-as-typed-criteria-with-examples provenance names 'can1357 oh my pi'
