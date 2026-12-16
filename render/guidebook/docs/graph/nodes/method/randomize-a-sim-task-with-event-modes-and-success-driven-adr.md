# Randomize a sim task with event modes and success-driven ADR

Method · `method:randomize-a-sim-task-with-event-modes-and-success-driven-adr`

Add domain randomization as event terms chosen by when they must apply (before start, at start, each reset, on an interval) and widen ranges from policy success with ADR.

- Source: https://github.com/isaac-sim/IsaacLab/blob/be13d848242455cd209316a9018a2d5e485bced7/skills/user/domain-randomization-events/SKILL.md
- First published 2022-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/isaac-sim/IsaacLab)
- Also called: adr, automatic domain randomization, domain randomization, event terms
- 'adr' also names, in rank order: `method:route-requirement-prose-into-proposal-decision-requirement-or-task-contract`
- 'domain randomization' also names, in rank order: `skill:render-box-sim-to-real-preparation`, `method:render-annotated-synthetic-training-images-with-blenderproc`

## When to use

A policy must be robust to physics, observation, visual or disturbance variation.

## Decide

Pick the event mode by when the property can legally change; use ADR only when success should drive the range.

## Inputs

What should vary, workflow type, active backend.

## Method

List the varying quantities; check the randomization function supports the backend; choose prestartup for authored stage properties, startup for one-time setup, reset for per-episode, interval for disturbances; for colour use a declared visual material; configure ADR ranges tied to a success metric.

## Expected artifact

An events config and, if used, an ADR curriculum.

## Check

Log sampled values per episode; confirm unsupported backends error rather than silently skip.

## Failure clue

Stage-level properties randomized after start have no effect.

## Provenance

isaac-sim/IsaacLab skills/user/domain-randomization-events/SKILL.md

## Links

- part of [Isaac Lab](../repo/isaac-sim--isaaclab.md) (`repo:isaac-sim/isaaclab`): method:randomize-a-sim-task-with-event-modes-and-success-driven-adr provenance names 'isaac sim isaaclab'
