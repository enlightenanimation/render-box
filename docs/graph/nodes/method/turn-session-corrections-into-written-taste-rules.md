# Turn session corrections into written taste rules

Method · `method:turn-session-corrections-into-written-taste-rules`

After a session, collect each correction the person made, turn it into a rule with its reason, and write it to the design doc, a project skill or a lint check so the next session does not repeat it.

- Source: https://github.com/emilkowalski/skills/blob/f2a50de0df80919bea4a498af1c7d2b38bce5ebf/skills/learn-taste/SKILL.md
- First published 2026-03-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/emilkowalski/skills)
- Also called: corrections to rules, learn taste

## When to use

A person repeatedly corrected design choices in a session.

## Decide

Prefer an automatic lint check when the rule is mechanical.

## Inputs

Session transcript, existing rules.

## Method

Find corrections; generalise each to a rule with why; dedupe against existing rules; write to the right place.

## Expected artifact

New rules with reasons.

## Check

Next session on a similar task needs no repeat correction.

## Failure clue

Rules that only restate one instance.

## Provenance

emilkowalski/skills skills/learn-taste/SKILL.md

## Links

- alternative to [Let a meta-agent rewrite the harness from failure traces](let-a-meta-agent-rewrite-the-harness-from-failure-traces.md) (`method:let-a-meta-agent-rewrite-the-harness-from-failure-traces`): human corrections become rules, not model-found failure traces
- part of [Emil Kowalski skills](../repo/emilkowalski--skills.md) (`repo:emilkowalski/skills`): method:turn-session-corrections-into-written-taste-rules provenance names 'emilkowalski skills'
