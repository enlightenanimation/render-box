# Prove a PCB routing plan before running it

Method · `method:prove-a-pcb-routing-plan-before-running-it`

Write a routing plan (fanout, pairs, power nets, order) and check it read-only against the board before any routing runs, with an exit code that separates a crash from a failed rule.

- Source: https://github.com/drandyhaas/kicadroutingtools/blob/7986ddf0e916f175ad4e3a64f5658cdc0ac2acf4/.claude/skills/plan-pcb-routing/scripts/route_plan_check.py
- First published 2025-12-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/drandyhaas/KiCadRoutingTools)
- Also called: fail-closed plan, routing plan check

## When to use

An expensive routing run is about to start from an agent-written plan.

## Decide

Check the plan with code, no model in the loop; a crash must never read as a verdict.

## Inputs

Plan script or judging chain, board file.

## Method

1) Analyse the board: fanout needs, pairs, power and ground. 2) Write the plan. 3) Run the checker. 4) Fix failed rules. 5) Route.

## Expected artifact

A checked plan and its run.

## Check

Checker exits clean (0); notes reviewed.

## Failure clue

Exit code 1 treated as a finding; plan names boards that do not match.

## Provenance

drandyhaas/kicadroutingtools plan-pcb-routing SKILL.md and scripts/route_plan_check.py

## Links

- part of [KiCadRoutingTools](../repo/drandyhaas--kicadroutingtools.md) (`repo:drandyhaas/kicadroutingtools`): method:prove-a-pcb-routing-plan-before-running-it provenance names 'drandyhaas kicadroutingtools'
- uses [KiCad](../tool/kicad.md) (`tool:kicad`): read in drandyhaas/kicadroutingtools at 6708668ccdae: .claude/skills/plan-pcb-routing/scripts/route_plan_check.py names 'kicad'

## Linked from

- [PCB router stress test on stripped open boards](../verifier/pcb-router-stress-test-on-stripped-open-boards.md) (`verifier:pcb-router-stress-test-on-stripped-open-boards`) verifies this
