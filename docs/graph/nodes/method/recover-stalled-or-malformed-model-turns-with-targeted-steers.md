# Recover stalled or malformed model turns with targeted steers

Method · `method:recover-stalled-or-malformed-model-turns-with-targeted-steers`

Classify why an agent turn ended badly (empty reply, length cut, malformed tool call, announced-but-undone work, stream stall, leaked tool markup) and inject a short hidden steer matched to that cause instead of failing the run.

- Source: https://github.com/can1357/oh-my-pi/tree/28d999a1b096beb5f5790340038ef2549b40b13c
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: auto continue, empty response retry, unexpected stop detection

## When to use

An unattended agent loop ends a turn without the work it promised, or the provider returns an empty, truncated or malformed response.

## Decide

Pick the recovery by cause: a typed judge decides whether a final message is an unexpected stop; each other failure gets its own one-paragraph continuation steer.

## Inputs

The last assistant message, the user's request, the stop reason from the provider, the partial tool call if any.

## Method

Run a small judge over the final message with labelled examples of 'announces work then stops' versus 'done or legitimately asking'. On a positive, or on empty/length/malformed/stall stop reasons, append a hidden user-role steer that states what went wrong and asks the model to continue from where it stopped (re-issue the call in valid form, resume the cut edit, do the announced step). Cap retries per turn.

## Expected artifact

A run that continues to completion instead of ending on 'Let me run the tests next.'

## Check

Count turns that end with announced-but-undone work before and after; replay a set of known stalled transcripts and confirm the judge labels them.

## Failure clue

The judge flags genuine questions to the user as stops and the agent acts without permission, or retries loop without a cap.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/judge/unexpected-stop.json ; packages/coding-agent/src/prompts/system/*-retry.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:recover-stalled-or-malformed-model-turns-with-targeted-steers provenance names 'can1357 oh my pi'
