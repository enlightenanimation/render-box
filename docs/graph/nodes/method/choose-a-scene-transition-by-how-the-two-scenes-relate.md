# Choose a scene transition by how the two scenes relate

Method · `method:choose-a-scene-transition-by-how-the-two-scenes-relate`

Pick each transition for the relation between scenes (continuation, next point, drift, rupture) and the energy of the moment, then build it from a catalogue of deterministic CSS and GSAP recipes with fixed visibility rules.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/hyperframes/references/transitions.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: crossfade push iris, scene transitions, transition catalog

## When to use

A multi-scene HTML video needs transitions that mean something rather than one default fade.

## Decide

Crossfade for continuity, push for the next point, blur for drift, cover or shutter for a section break, destruction or glitch only for high energy; scale blur and duration with energy.

## Inputs

Scene list with their relation and energy level, the composition timeline.

## Method

Keep scene 1 visible and later scene containers hidden by default, reveal through the timeline only, and swap scenes while covered. For each boundary, name the relation, choose the family, take its recipe (timing, eases, overlay elements), scale intensity by energy, and keep every transition seek-safe with no randomness.

## Expected artifact

A composition whose scene changes are each named and built from one recipe.

## Check

Scrub across each boundary frame by frame: no flash of both scenes, no stuck overlay, same output when seeked out of order.

## Failure clue

Every boundary uses the same transition; a scene left at opacity 0 because a reveal tween was skipped by seeking.

## Provenance

nateherkai/hyperframes-student-kit .claude/skills/hyperframes/references/transitions.md and transitions/catalog.md

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:choose-a-scene-transition-by-how-the-two-scenes-relate provenance names 'nateherkai hyperframes student kit'
- uses [GSAP](../tool/gsap.md) (`tool:gsap`): method:choose-a-scene-transition-by-how-the-two-scenes-relate summary names 'gsap'
