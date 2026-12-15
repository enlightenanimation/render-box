# Write agent rules as a tagged one-rule-per-line codebook

Method · `method:write-agent-rules-as-a-tagged-one-rule-per-line-codebook`

Compress an AGENTS.md into a key of tags (must, never, fixed decision, verify, read), scope paths and abbreviations, then one rule per line; a new abbreviation must be added to the key before use.

- Source: https://github.com/shoal-rat/majo-no-tabitabi/blob/897b4befe8db0f698387fcd6a8899c421c9142e0/AGENTS.md
- First published 2026-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/shoal-rat/majo-no-tabitabi)
- Also called: agents.md format, compressed agent rules, rule codebook

## When to use

A large project AGENTS.md is long and agents miss rules.

## Decide

Name the source of truth that wins conflicts; separate fixed decisions from preferences.

## Inputs

Existing guidance, repo layout.

## Method

Define tags and lexicon; rewrite each rule as TAG scope: rule; group into read, must, never and verify sections; point verify rules at runnable commands.

## Expected artifact

A short codebook AGENTS.md.

## Check

Every abbreviation used is defined in the key; verify rules name a command.

## Failure clue

Undefined shorthand that agents misread.

## Provenance

shoal-rat/majo-no-tabitabi@897b4bef AGENTS.md

## Links

- part of [Witch's Journey fan game](../repo/shoal-rat--majo-no-tabitabi.md) (`repo:shoal-rat/majo-no-tabitabi`): method:write-agent-rules-as-a-tagged-one-rule-per-line-codebook provenance names 'shoal rat majo no tabitabi'
