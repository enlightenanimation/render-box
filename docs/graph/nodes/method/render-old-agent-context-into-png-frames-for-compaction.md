# Render old agent context into PNG frames for compaction

Method · `method:render-old-agent-context-into-png-frames-for-compaction`

Compact a long agent session by serializing older turns locally into dense PNG pages that a vision model reads later, instead of paying another LLM summary call.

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

post:2100807120614834655; post:2100815992079446431; https://omp.sh

## Links

- uses [omp agent harness](../project/omp.md) (`project:omp`)

## Linked from

- [Pin the deliverable findings first in context compaction](pin-the-deliverable-findings-first-in-context-compaction.md) (`method:pin-the-deliverable-findings-first-in-context-compaction`) alternative to this
- [Run a staged agent workflow as fresh sessions from stage cards](run-a-staged-agent-workflow-as-fresh-sessions-from-stage-cards.md) (`method:run-a-staged-agent-workflow-as-fresh-sessions-from-stage-cards`) alternative to this
- [Read back text from rendered context images](../verifier/read-back-text-from-rendered-context-images.md) (`verifier:read-back-text-from-rendered-context-images`) verifies this
