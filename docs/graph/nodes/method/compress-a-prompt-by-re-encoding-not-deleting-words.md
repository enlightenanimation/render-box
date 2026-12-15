# Compress a prompt by re-encoding, not deleting words

Method · `method:compress-a-prompt-by-re-encoding-not-deleting-words`

Shrink a system prompt, tool description or spec by re-framing each claim into a denser register a cold reader can still execute, then review the result against the source for lost or changed obligations.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/compress/prompts/system.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: prompt compression, token budget

## When to use

A prompt or tool description costs too many tokens on every request.

## Decide

Rewrite claim by claim; never just drop function words; follow with a separate review pass.

## Inputs

The source text and its role (system prompt, tool doc, spec).

## Method

Compress one text at a time; keep every obligation, condition and exception; use terse imperative register; then a reviewer compares compressed and source and flags any rule that weakened, vanished or became ambiguous.

## Expected artifact

A shorter prompt with the same executable meaning.

## Check

Reviewer pass listing every obligation in source and its location in the output; behavioural eval before and after.

## Failure clue

Telegraphic text whose conditions became ambiguous to a model reading it cold.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/compress/prompts/system.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:compress-a-prompt-by-re-encoding-not-deleting-words provenance names 'can1357 oh my pi'
