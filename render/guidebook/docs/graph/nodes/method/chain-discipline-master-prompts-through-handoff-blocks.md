# Chain discipline master prompts through handoff blocks

Method · `method:chain-discipline-master-prompts-through-handoff-blocks`

Reusable master prompts for design, OSS scouting, building, design polish, integration, adversarial testing, docs and operations, each emitting a machine-readable HANDOFF block that is the next stage's input.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/masters/README.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: agent assembly line, handoff block, master prompts, prompt relay

## When to use

Taking an idea to a shipped feature through several agent sessions without human glue.

## Decide

Run stages in order or skip ones that do not apply; each stage re-derives any state it was not handed.

## Inputs

A target feature or surface; the previous stage's HANDOFF block.

## Method

Stage 0 finds the idea; then architect, scout, builder, designer, integrator, adversary, storyteller, operator; each ends with a HANDOFF block in a fixed format read by the next.

## Expected artifact

A chain of reports with HANDOFF blocks and a shipped, documented feature.

## Check

Each HANDOFF parses as the next stage's input; the adversary stage attacks the work before release.

## Failure clue

Stages lose context because the handoff is prose, not a fixed block.

## Provenance

nirholas/three.ws@3c76d24 prompts/masters/README.md and 01-09

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:chain-discipline-master-prompts-through-handoff-blocks provenance names 'nirholas three ws'
