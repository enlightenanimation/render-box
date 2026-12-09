# Animate only composite properties within frame budget

Method · `method:animate-only-composite-properties-within-frame-budget`

Keep web animation smooth by animating transform and opacity, moving motion off a busy main thread, and profiling dropped frames to their cause.

- Also called: animation performance, jank fix

## When to use

An animation stutters or a property must be chosen.

## Decide

Never animate layout properties; use will-change sparingly.

## Inputs

Animation code, performance trace.

## Method

Replace layout properties with transforms; move to compositor-driven animation; record a trace; locate long tasks or layout thrash; fix.

## Expected artifact

Animation at display rate.

## Check

Trace shows no layout/paint per frame during the animation.

## Failure clue

Layer explosion from will-change everywhere.

## Provenance

emilkowalski/skills skills/animation-performance/SKILL.md

## Links

- part of [Emil Kowalski skills](../repo/emilkowalski--skills.md) (`repo:emilkowalski/skills`)
