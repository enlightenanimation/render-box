# Capture an agent's purpose, boundaries and success as a durable file

Method · `method:capture-an-agents-purpose-as-a-durable-ethos-file`

Scan code and docs to infer implementation facts, then interview the owner on mission, must-nots and success criteria before writing one file that builders and evaluators read first.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/ethos-explore/skill-card.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: agent purpose document, ethos

## When to use

Building, evaluating or changing an agent whose intent lives only in code and traces.

## Decide

Always interview; a complete-looking scan does not replace intent the source cannot hold.

## Inputs

codebase, docs, owner answers

## Method

Scan; draft implementation-shaped fields; ask at least three intent questions; write the file with purpose, behaviours, boundaries and success criteria; route later reviews through it.

## Expected artifact

ethos.md

## Check

Evaluators can derive pass/fail criteria from the file alone.

## Failure clue

Intent guessed from traces; file never updated after behaviour changes.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/ethos-explore/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:capture-an-agents-purpose-as-a-durable-ethos-file provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
