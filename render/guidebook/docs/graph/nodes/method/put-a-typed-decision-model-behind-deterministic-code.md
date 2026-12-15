# Put a typed decision model behind deterministic code

Method · `method:put-a-typed-decision-model-behind-deterministic-code`

Ask a fast model focused typed questions about one state (route choice, severity score, yes/no/unsure with a distribution) and let code combine the answers, apply thresholds and authorisation, and choose a reversible action or a review fallback.

- Source: https://github.com/anil-matcha/awesome-jev-by-typesafe/blob/0caa1261f2de600cef05feccb277459c5963d49c/docs/coding-agent-use-cases.md
- First published 2026-10-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Anil-matcha/awesome-jev-by-typesafe)
- Also called: LLM as classifier gate, System One model, confidence gate, typed decision

## When to use

A harness needs many cheap gates (triage, routing, does the output support the claim) where a full agent is too slow or costly.

## Decide

The model answers questions; code decides and acts. High-impact actions never rest on the model alone; uncertain answers go to review.

## Inputs

Unstructured state; a small set of typed questions with options; thresholds per action.

## Method

Serialise the state. Ask each question as a choice, score or yes/no/unsure with its distribution. Combine answers in code with explicit thresholds. Route confident cases to reversible actions and uncertain or high-impact ones to a reviewer or fallback. Log distributions to tune thresholds.

## Expected artifact

A decision record with per-question distributions and the code path taken.

## Check

Threshold sweeps on labelled cases show accuracy at each confidence level; no irreversible action without a code rule.

## Failure clue

One mega-question instead of focused ones; thresholds hidden in prompts; acting on a low-margin distribution.

## Provenance

Anil-matcha/awesome-jev-by-typesafe docs/jev-use-case-playbook.md, examples/python/decision_policies.py @0caa1261

## Links

- part of [awesome-jev-by-typesafe](../repo/anil-matcha--awesome-jev-by-typesafe.md) (`repo:anil-matcha/awesome-jev-by-typesafe`): method:put-a-typed-decision-model-behind-deterministic-code provenance names 'anil matcha awesome jev by typesafe'
