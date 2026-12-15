# State the limit the next check enforces inside the generation prompt

Method · `method:state-the-checked-limit-inside-the-generation-prompt`

Write into the generator's prompt the exact limit the following validator enforces (for example minimum wall thickness and its basis) and test that prompt and check quote the same number.

- Source: https://github.com/codeofaxel/Kiln/blob/91ccf6a71fe5d84d218a6b6f8cf83d66b690c9c9/kiln/tests/test_design_prompts_state_the_checked_wall.py
- First published 2026-02-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/codeofaxel/Kiln)
- Also called: minimum wall thickness prompt, prompt states the gate, validator-aligned prompt

## When to use

A model writes a design that a deterministic check will then accept or reject.

## Decide

Feed the gate's threshold forward into the prompt instead of letting the model guess.

## Inputs

Material limits source, the prompt builder, the validator.

## Method

Look up the limit; render it into the prompt with its basis; have the validator use the same lookup; add a test that parses the prompt's number and compares it with the validator's threshold for every material.

## Expected artifact

Prompts and checks that agree on each limit.

## Check

Parametrised test over materials passes; generated parts rarely fail the wall check.

## Failure clue

Prompt and validator drifting apart after a limit table update.

## Provenance

codeofaxel/Kiln kiln/tests/test_design_prompts_state_the_checked_wall.py

## Links

- part of [kiln](../repo/codeofaxel--kiln.md) (`repo:codeofaxel/kiln`): method:state-the-checked-limit-inside-the-generation-prompt provenance names 'codeofaxel kiln'
