# Render old agent context into PNG frames for compaction

Method · `method:render-old-agent-context-into-png-frames-for-compaction`

Compact a long agent session by serializing older turns locally into dense PNG pages that a vision model reads later, instead of paying another LLM summary call.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/snapcompact/README.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)

## When to use

An agent session nears its context limit and summary-based compaction is slow or loses detail.

## Decide

Keep recent turns as text; render older context as images when the model reads images cheaply.

## Inputs

Old conversation turns, a fixed font and page size, a vision-capable model.

## Method

Serialize older turns to text, typeset them densely onto fixed-size PNG frames locally, replace those turns with the frames, keep recent turns verbatim.

## Expected artifact

A set of PNG context frames plus the untouched recent text.

## Check

Ask the model questions answered only in the imaged turns; compare answers with the text originals; time the compaction.

## Failure clue

Model misreads small glyphs or tables in the frames; facts from compacted turns are lost or invented.

## Provenance

saved reference; saved reference; https://omp.sh

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): graph-locators.json: definition read in can1357/oh-my-pi at 28d999a1b096beb5f5790340038ef2549b40b13c, packages/snapcompact/README.md
- uses [omp agent harness](../project/omp.md) (`project:omp`): method:render-old-agent-context-into-png-frames-for-compaction provenance names 'omp'

## Linked from

- [Pin the deliverable findings first in context compaction](pin-the-deliverable-findings-first-in-context-compaction.md) (`method:pin-the-deliverable-findings-first-in-context-compaction`) alternative to this
