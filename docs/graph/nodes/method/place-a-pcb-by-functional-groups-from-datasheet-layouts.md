# Place a PCB by functional groups from datasheet layouts

Method · `method:place-a-pcb-by-functional-groups-from-datasheet-layouts`

Place a board as a person would: lock fixed parts, group parts by function, copy each switching or RF stage from its datasheet layout, anneal over seeds, fast-route the best seeds and keep the winner.

- Source: https://github.com/drandyhaas/kicadroutingtools/blob/7986ddf0e916f175ad4e3a64f5658cdc0ac2acf4/.claude/skills/plan-pcb-placement/SKILL.md
- First published 2025-12-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/drandyhaas/KiCadRoutingTools)
- Also called: functional grouping, kicad autoplace, pcb placement agent

## When to use

An unplaced or badly placed KiCad board must be laid out, optionally routed.

## Decide

The agent judges groups, orientation and datasheet templates; code anneals and scores; the outline never changes.

## Inputs

Board file, project rules, datasheets, any regions or mechanical facts.

## Method

1) Place and lock fixed parts. 2) Emit intent. 3) Group parts by role (check what each part really is). 4) Orient connectors. 5) Apply datasheet layouts as templates. 6) Anneal 12 seeds, half scattered, half grouped. 7) Fast-route the best six and keep one. 8) Route in full mode. 9) Independent verification and report.

## Expected artifact

Placed (and routed) board with REPORT.md and a verifier verdict.

## Check

Independent grade at the project's declared rules; buildability checks pass.

## Failure clue

Parts grouped by reference prefix alone; regulator support parts drift from the datasheet pattern.

## Provenance

drandyhaas/kicadroutingtools .claude/skills/plan-pcb-placement (SKILL.md, references/part-roles.md, placement-lessons.md)

## Links

- part of [KiCadRoutingTools](../repo/drandyhaas--kicadroutingtools.md) (`repo:drandyhaas/kicadroutingtools`): method:place-a-pcb-by-functional-groups-from-datasheet-layouts provenance names 'drandyhaas kicadroutingtools'
- uses [KiCad](../tool/kicad.md) (`tool:kicad`): method:place-a-pcb-by-functional-groups-from-datasheet-layouts trigger names 'kicad'

## Linked from

- [Independent PCB placement grade](../verifier/independent-pcb-placement-grade.md) (`verifier:independent-pcb-placement-grade`) verifies this
