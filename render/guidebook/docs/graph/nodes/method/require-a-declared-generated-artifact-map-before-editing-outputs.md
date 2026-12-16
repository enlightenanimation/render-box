# Require a declared generated-artifact map before editing outputs

Method · `method:require-a-declared-generated-artifact-map-before-editing-outputs`

Before an agent edits a file, check whether the repository declares it generated (docs table, codegen config, regenerate-then-diff CI step, owned lockfile); if no map is declared say so and stop guessing from names.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-verification-gate/references/generated-artifact-provenance.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: codegen provenance, do not edit, generated files

## When to use

An agent's diff touches files that may be regenerated (schemas, bindings, manifests, rendered assets).

## Decide

Never infer generation from filename patterns or 'DO NOT EDIT' headers.

## Inputs

Contributor docs, codegen configs, CI steps.

## Method

Look up the declared map; if the path is generated, edit the source and run the regeneration command plus its gate; else report map_not_declared.

## Expected artifact

Edit routed to the generator source, or an explicit map_not_declared note.

## Check

Regeneration leaves a clean tree.

## Failure clue

Edits that vanish on the next regeneration; correct hand edits pushed into a generator that does not own them.

## Provenance

rlaope/oh-my-hermes .claude/agent-skills/omh-verification-gate/references/generated-artifact-provenance.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:require-a-declared-generated-artifact-map-before-editing-outputs provenance names 'rlaope oh my hermes'
