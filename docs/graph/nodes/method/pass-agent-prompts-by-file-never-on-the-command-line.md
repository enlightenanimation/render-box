# Pass agent prompts by file or channel, never on the command line

Method · `method:pass-agent-prompts-by-file-never-on-the-command-line`

A harness that puts the task or system prompt in argv can be killed by its own task (pkill -f on a word) and leaks it to process listings; write it to a file or send it over the agent protocol instead.

- Source: https://github.com/PrimeIntellect-ai/verifiers/blob/c3d7642acaa0b76adc3ed2c0f7ed08990183b35d/tests/unit/harnesses/test_prompt_transport.py
- First published 2025-01-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/PrimeIntellect-ai/verifiers)
- Also called: argv leak, harness hygiene, pkill -f, prompt transport

## When to use

Wrapping any CLI coding agent in a sandbox harness.

## Decide

Deliver prompt text through a written file or the protocol channel for every harness.

## Inputs

The harness launch code, the task and system prompt.

## Method

Write the prompt with the runtime's file write (or send it over ACP), and pass only the path. Test every harness with sentinel strings: record each argv and assert the sentinels never appear.

## Expected artifact

Harness launches whose argv carries no prompt text.

## Check

Unit test with sentinel task/system strings over all harness classes.

## Failure clue

An agent task that kills processes matching a word also kills its own harness.

## Provenance

PrimeIntellect-ai/verifiers tests/unit/harnesses/test_prompt_transport.py @c3d7642

## Links

- part of [verifiers](../repo/willccbb--verifiers.md) (`repo:willccbb/verifiers`): method:pass-agent-prompts-by-file-never-on-the-command-line provenance names 'verifiers'
