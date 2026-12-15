# Author an assembly one component at a time with live readback gates

Method · `method:author-an-assembly-one-component-at-a-time-with-live-readback-gates`

Keep one headful editor session open; for each component define its contract and local datum in SI metres, build one small plan, apply it, then stop until a typed scene readback and a scripted gate agree with what the screenshot shows before starting the next component.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/interactive-component-authoring/SKILL.md
- First published 2022-05-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/LunCoSim/lunco-sim)
- Also called: assembly editor, checkpoint loop, component by component, interactive authoring

## When to use

A rover, lander or articulated assembly must be built or repaired so that it is dimensionally right and visibly connected.

## Decide

The unit of progress is one component, not a whole-vehicle script; stop at every checkpoint that could change the design.

## Inputs

Live editor session, target USD document, component list with dimensions.

## Method

Discover the exact document, preview, view and edit target. Define the component's contract and datum. Build one pure plan and apply it. Inspect the live projection with a screenshot, read back typed USD facts (dimensions, frames, colliders, joints) and run the component's scripted gate. Fix until readback, gate and picture agree, then move to the next component.

## Expected artifact

An assembly whose every part passed its own readback and visual gate.

## Check

Typed queries match the declared dimensions and frames; screenshots show parts attached in the right frame.

## Failure clue

Parts that look disconnected or sit in the wrong frame after a whole-vehicle batch edit.

## Provenance

https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/interactive-component-authoring/SKILL.md; https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/assembly-quality/SKILL.md

## Links

- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`): method:author-an-assembly-one-component-at-a-time-with-live-readback-gates provenance names 'luncosim lunco sim'
- uses [USD](../format/usd.md) (`format:usd`): method:author-an-assembly-one-component-at-a-time-with-live-readback-gates inputs names 'usd'

## Linked from

- [Drive and verify a headful simulator through its event API](../verifier/drive-and-verify-a-headful-simulator-through-its-event-api.md) (`verifier:drive-and-verify-a-headful-simulator-through-its-event-api`) verifies this
