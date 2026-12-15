# Block risky agent edits with regex hook rules

Method · `method:block-risky-agent-edits-with-regex-hook-rules`

Declare hook rules that match a tool event (file edit or shell command) by regex on path or new text and block or warn with an explanation of the safe alternative.

- Source: https://github.com/openstory-so/openstory/blob/27df9b25ff10ead41eb4c17d7fb844a011f80af0/.claude/hookify.block-d1-unsafe-migration-sql.local.md
- First published 2025-08-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/openstory-so/openstory)
- Also called: agent guardrail, hookify, pretooluse hook
- 'pretooluse hook' also names, in rank order: `method:path-scoped-rules-and-write-read-guard-hooks`

## When to use

An agent keeps making a known-dangerous change.

## Decide

Block only exact risky patterns and say what to do instead.

## Inputs

Event type, field, regex, action, message.

## Method

Write one rule per hazard; match path and content; choose block or warn; message names the safe route.

## Expected artifact

Rule files loaded by the hook plugin.

## Check

A matching edit is blocked; a safe edit passes.

## Failure clue

Over-broad regex blocking normal work.

## Provenance

github.com/openstory-so/openstory .claude/hookify.*.local.md

## Links

- part of [OpenStory](../repo/openstory-so--openstory.md) (`repo:openstory-so/openstory`): method:block-risky-agent-edits-with-regex-hook-rules provenance names 'openstory so openstory'
