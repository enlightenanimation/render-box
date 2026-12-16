# Interrupt repeated tool-call loops

Method · `method:interrupt-repeated-tool-call-loops`

Detect when an agent repeats the same tool call pattern (or calls tools that do not exist) for several turns and inject a system interrupt that forbids the repeat and asks for a different operation or a summary.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/tool-call-loop-redirect.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: loop detection, tool call loop

## When to use

An agent harness runs long unattended loops where a model may call the same tool with the same arguments repeatedly.

## Decide

Break the loop in the harness with a typed interrupt naming the repeated call, not by ending the run.

## Inputs

Recent tool calls with argument summaries and the last truncated result.

## Method

Hash each turn's tool name and argument summary; after N identical consecutive turns, or N turns of unknown tool names, append a system-interrupt block quoting the pattern and last result, forbidding the same pattern this turn, and offering 'change the operation, pick another tool, or summarize and yield'.

## Expected artifact

Loop broken within one turn of the interrupt.

## Check

Replay sessions with known loops and measure turns wasted before and after the interrupt.

## Failure clue

Threshold too low interrupts legitimate polling; too high wastes tokens.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/tool-call-loop-redirect.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:interrupt-repeated-tool-call-loops trigger names 'agent harness'
