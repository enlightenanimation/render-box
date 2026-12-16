# Plan and repair USD physics articulation from part boxes with simulation feedback

Method · `method:plan-and-repair-usd-physics-articulation-from-part-boxes-with-sim-feedback`

From part names, per-instance bounding boxes and a deterministic motion brief, plan links and joints (revolute, prismatic, fixed) with axes and anchors, author USD Physics, and repair the plan from validator, topology, anchor-geometry and simulation feedback.

- Source: https://github.com/spatiaos/procedura/blob/2bbbbccb891a4c53a96de24750b7b366eebee574/prompts/motion_author_system.md
- First published 2026-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/SpatiaOS/Procedura)
- Also called: Isaac Sim rigging, USD physics joints, articulation, mechanical joints

## When to use

A modelled mechanical object (wheels, lids, arms) must move correctly in a physics simulator.

## Decide

Each reused module placement is its own rigid body; joints come from geometric evidence, not from names alone.

## Inputs

Object text, part instances with assembled boxes, motion brief with geometric evidence.

## Method

Plan a motion graph: links grouping parts, a parent per moving link, joint type, world axis and anchor point, limits. Validate coverage (every part in a link), tree topology, and that anchors sit on contact geometry. Author USD Physics, run a simulation where available, and send all deterministic feedback to a repair pass that edits the plan until clean.

## Expected artifact

A USD file with articulation and a validated motion plan.

## Check

Validator and topology checks pass; simulated joints move about the intended axes without explosions.

## Failure clue

Joint anchored in empty space; parts left out of any link; four wheels merged into one body.

## Provenance

spatiaos/procedura prompts/motion_plan_system.md, motion_author_system.md, motion_refine_system.md

## Links

- alternative to [Build articulated assets with a physics-checked review agent](build-articulated-assets-with-a-physics-checked-review-agent.md) (`method:build-articulated-assets-with-a-physics-checked-review-agent`): plans joints from part boxes with deterministic validators before simulation review
- part of [Procedura](../repo/spatiaos--procedura.md) (`repo:spatiaos/procedura`): method:plan-and-repair-usd-physics-articulation-from-part-boxes-with-sim-feedback provenance names 'spatiaos procedura'
- requires [NVIDIA Isaac Sim](../tool/isaac-sim.md) (`tool:isaac-sim`): method:plan-and-repair-usd-physics-articulation-from-part-boxes-with-sim-feedback method names 'usd physics'
- uses [USD](../format/usd.md) (`format:usd`): method:plan-and-repair-usd-physics-articulation-from-part-boxes-with-sim-feedback summary names 'usd'
