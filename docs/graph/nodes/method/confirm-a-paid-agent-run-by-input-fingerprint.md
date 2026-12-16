# Confirm a long or paid agent run by an input fingerprint

Method · `method:confirm-a-paid-agent-run-by-input-fingerprint`

Run the command first without confirmation so it only validates inputs and prints a summary and fingerprint; show it, end the turn, and after approval rerun with that fingerprint; any changed input invalidates it.

- Source: https://github.com/NVlabs/USDCraft/blob/8522224eb333df7752bd7b8fe291720e3e54e467/AGENTS.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVlabs/USDCraft)
- Also called: approve before run, dry check then confirm, fingerprint confirmation

## When to use

An agent is about to start an expensive or long generation for a person.

## Decide

Tie approval to the exact inputs, not to a yes in general.

## Inputs

Command and inputs.

## Method

Validate-only run prints summary plus fingerprint; user approves; rerun with the fingerprint; the tool refuses a mismatched fingerprint.

## Expected artifact

A run started only with an approved fingerprint.

## Check

Changing any input after approval makes the confirmed run refuse.

## Failure clue

Agents adding a skip-confirmation flag on their own.

## Provenance

NVlabs/USDCraft AGENTS.md

## Links

- part of [usdcraft](../repo/nvlabs--usdcraft.md) (`repo:nvlabs/usdcraft`): method:confirm-a-paid-agent-run-by-input-fingerprint provenance names 'nvlabs usdcraft'
