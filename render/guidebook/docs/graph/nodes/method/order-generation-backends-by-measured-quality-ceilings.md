# Order generation backends by measured quality ceilings

Method · `method:order-generation-backends-by-measured-quality-ceilings`

Choose the default order of 3D generation lanes from a fixed prompt and photo bench run with real jobs, reading numbers from the delivered files, not from configuration.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/942-best3d-01-trellis2-default-lane.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: backend ranking, lane ceilings, quality bench

## When to use

Several image/text-to-3D engines are available and the default must be picked or revisited.

## Decide

Rank by measured success, time, triangle and texture budget and score; change router order only when data disagree, with a test.

## Inputs

Fixed prompt/photo set; each reachable lane.

## Method

Run the bench per lane; mark undeployed lanes; read mesh numbers from the returned GLB accessors; validate files; record raw job ids; write a ceilings table and recommended order.

## Expected artifact

A per-lane ceilings doc with raw job ids and a router-order test.

## Check

Router order matches the measured ranking; returned GLBs validate with zero errors.

## Failure clue

A lane promoted because it is "configured first" while it has no successful jobs; avatar requests routed to the weaker lane.

## Provenance

nirholas/three.ws@3c76d24 prompts/incomplete/751-plan-forge-quality-bench-fleet-ceilings-remeasure.md; quality-bar/_generated/10/pass-2026-09-08/REPORT.md; 942-best3d-01

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:order-generation-backends-by-measured-quality-ceilings provenance names 'nirholas three ws'
