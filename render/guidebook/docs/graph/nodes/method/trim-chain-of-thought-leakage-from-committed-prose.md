# Trim chain-of-thought leakage from committed prose

Method · `method:trim-chain-of-thought-leakage-from-committed-prose`

Audit comments, docs and notes for text written from the authoring session's vantage (decision numbers, "no longer", review history, hedged plans) and rewrite it as a present-tense contract.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/skills/dsh-trim-cot-leakage/SKILL.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: agent-written comments, cot leakage, prose cleanup
- 'agent written comments' also names, in rank order: `method:write-code-comments-for-two-readers-by-item-visibility`

## When to use

Agent-written code or docs cite session-only artifacts, narrate the change, or address a reviewer.

## Decide

Keep obligations and invariants; delete narration, dead citations and planning residue.

## Inputs

Changed files: comments, JSDoc, docs, notes.

## Method

Scan for session citations, change narration words, stack or review vantage and hedges; for each hit state the lasting contract or delete it.

## Expected artifact

Prose that reads correctly to someone who never saw the session.

## Check

Grep the diff for the listed narration patterns; none remain without a contract reason.

## Failure clue

Comments like "used to" or "(decision 4)" survive into main.

## Provenance

https://github.com/deepseek-ai/deepseek-harness .agents/skills/dsh-trim-cot-leakage/SKILL.md

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:trim-chain-of-thought-leakage-from-committed-prose provenance names 'deepseek ai deepseek harness'
