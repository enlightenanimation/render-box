# Block risky agent edits with regex hook rules

Method · `method:block-risky-agent-edits-with-regex-hook-rules`

Declare hook rules that match a tool event (file edit or shell command) by regex on path or new text and block or warn with an explanation of the safe alternative.

- Also called: agent guardrail, hookify, pretooluse hook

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

- part of [OpenStory](../repo/openstory-so--openstory.md) (`repo:openstory-so/openstory`)
