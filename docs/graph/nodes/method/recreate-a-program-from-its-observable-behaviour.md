# Recreate a program from its observable behaviour

Method · `method:recreate-a-program-from-its-observable-behaviour`

Give an agent a reference executable and its docs and require a clean-room reimplementation, treating the binary as a queryable spec; a judge disqualifies wrapping or copying the original.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/metaharness/src/compaction/prompts/programbench-system.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: behavioural cloning of programs, clean-room reimplementation, program bench

## When to use

Testing or training a model to write programs that approximate an existing system from behaviour alone.

## Decide

Use the reference only through its normal interface; forbid source lookup and wrapping; score by behavioural tests.

## Inputs

Reference executable, bundled documentation, a sandbox without internet.

## Method

The agent probes the executable with inputs, records outputs, writes an independent implementation, and compares behaviour; long runs use context resets with an archive file and a judge deciding which turns to keep.

## Expected artifact

An independent program whose outputs match the reference on held-out probes.

## Check

Differential test against the reference on unseen inputs; automated check for wrapping or copied source.

## Failure clue

Calls the reference binary from the submission, or overfits visible probes.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/metaharness/src/compaction/prompts/programbench-system.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:recreate-a-program-from-its-observable-behaviour provenance names 'can1357 oh my pi'
