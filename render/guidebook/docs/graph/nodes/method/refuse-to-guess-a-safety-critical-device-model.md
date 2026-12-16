# Refuse to guess a device model that switches on safety limits

Method · `method:refuse-to-guess-a-safety-critical-device-model`

When a config field switches on safety gates, suggest a value only from the maker's published mapping and require confirmation; offer no default where any guess could be dangerous.

- Source: https://github.com/codeofaxel/Kiln/blob/91ccf6a71fe5d84d218a6b6f8cf83d66b690c9c9/kiln/src/kiln/cli/printer_model_prompt.py
- First published 2026-02-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/codeofaxel/Kiln)
- Also called: no silent inference, printer model prompt, safety config confirmation

## When to use

Setting up hardware control where a wrong model silently disables or mis-sets safety checks.

## Decide

A refusal beats a wrong guess; never infer silently from memory.

## Inputs

Device serial or type, the official prefix table.

## Method

Map serial prefixes from the official table; offer as a default the user must accept; for generic backends list common keys and require a typed choice; catch typos with close-match validation; nag configs missing the field.

## Expected artifact

A confirmed model field in config.

## Check

Unknown serials return no suggestion; tests pin every official prefix.

## Failure clue

An unsourced table mapping a large machine to a small one.

## Provenance

codeofaxel/Kiln kiln/src/kiln/cli/printer_model_prompt.py, kiln/tests/test_printer_model_prompt.py

## Links

- part of [kiln](../repo/codeofaxel--kiln.md) (`repo:codeofaxel/kiln`): method:refuse-to-guess-a-safety-critical-device-model provenance names 'codeofaxel kiln'
