# Treat a tool refusal as information and change the next try

Method · `method:treat-a-tool-refusal-as-information-and-change-the-next-try`

When a command answers refused or a preview says it would not keep the change, read the error code, hint and details, never resend the same call, never loosen a guard without asking, and choose a different next step.

- Source: https://github.com/curiocrafter/curiomesh/blob/63266ffb6b76945e1ffa49fa595a5e6529a28bb4/skills/curiomesh-read-refusals/SKILL.md
- First published 2025-08-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/CurioCrafter/CurioMesh)
- Also called: agent error recovery, guarded tools, refusal handling

## When to use

An agent drives a tool with guards (budgets, caps, previews) and a call is refused.

## Decide

A refusal changes nothing and is evidence; the person owns guard values.

## Inputs

The refusal payload (code, message, hint, details), current state step.

## Method

Read where the refusal reason lives (command error fields or preview flags). Map the code to its meaning, pick a different tool, option or region suggested by the hint, preview it, and only ask the person when the only remaining route is to relax their guard.

## Expected artifact

A changed, successful next call or a clear question to the person.

## Check

No identical retry in the log; guards unchanged unless the person agreed.

## Failure clue

Retry loops of the same refused call; silently raising the detail-loss cap.

## Provenance

curiocrafter/curiomesh skills/curiomesh-read-refusals/SKILL.md

## Links

- part of [CurioMesh](../repo/curiocrafter--curiomesh.md) (`repo:curiocrafter/curiomesh`): method:treat-a-tool-refusal-as-information-and-change-the-next-try provenance names 'curiocrafter curiomesh'
