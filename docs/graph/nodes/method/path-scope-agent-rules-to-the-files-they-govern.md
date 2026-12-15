# Path-scope agent rules to the files they govern

Method · `method:path-scope-agent-rules-to-the-files-they-govern`

Keep short rule files that load only when the agent touches matching paths; each names the owning module and the closest check to run, and one source file is mirrored to other agent loaders.

- Source: https://github.com/trinity-works/frostwind/blob/537ed51d215096df54ab45770f4f811481a2986b/README.md
- First published 2026-11-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/trinity-works/frostwind)
- Also called: claude rules paths, cursor mdc rules, path scoped rules
- 'path scoped rules' also names, in rank order: `method:path-scoped-rules-and-write-read-guard-hooks`

## When to use

A large repository has subsystem laws an agent should follow without loading all of them every session.

## Decide

Always-on rules only for working method and reporting; every subsystem rule is path-scoped.

## Inputs

Subsystem owners, their tests, glob patterns.

## Method

1) Write one rule per subsystem with a paths filter. 2) State which module owns which decision and which test proves it. 3) Keep two or three unscoped rules (cost control, reporting). 4) Generate the other agent's format (Cursor .mdc) from the same source.

## Expected artifact

A rules folder with path filters and a generated mirror.

## Check

Touch a file in each area and confirm only its rule loads; mirror is regenerated without diff.

## Failure clue

Hand-edited mirrors drifting from the source rules.

## Provenance

https://github.com/trinity-works/frostwind/blob/537ed51d215096df54ab45770f4f811481a2986b/CLAUDE.md ; https://github.com/codepawl/crucible/blob/182149234edad5b8a123f7a87917ce2d8ef95cbd/.claude/rules/look.md

## Links

- part of [Frostwind](../repo/trinity-works--frostwind.md) (`repo:trinity-works/frostwind`): method:path-scope-agent-rules-to-the-files-they-govern provenance names 'trinity works frostwind'
