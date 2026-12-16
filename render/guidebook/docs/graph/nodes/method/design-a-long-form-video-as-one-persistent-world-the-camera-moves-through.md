# Design a long-form video as one persistent world the camera moves through

Method · `method:design-a-long-form-video-as-one-persistent-world-the-camera-moves-through`

Build the visual layer of a talking-head video as a single space that never resets: elements once drawn stay put, the camera moves between them, a spotlight picks the current item, and open loops stay visibly open until paid off.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/video-storytelling/reference/design-system.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: persistent world, spatial open loop, video storytelling, wall of slots

## When to use

A long explainer or listicle feels confusing or AI-made because a new graphic appears every few seconds.

## Decide

Decide a spatial grammar (direction means progress, height means human) once and hold it; never redraw, move or relabel a placed element.

## Inputs

Script with transcript timing, a locked design token set.

## Method

Lock a design system (five colours with fixed meanings, type tokens, luma-measured legibility). Lay out the world for the whole script (for N parallel items, a wall of N slots that fills as each is covered). Move the camera to each item as the narration reaches it, dim everything else, and leave unanswered slots visible. Time camera moves to transcript words and verify legibility and continuity per section.

## Expected artifact

Section compositions sharing one world geometry and token set.

## Check

Contact sheet across sections shows the same world growing; no element changes position or label between sections.

## Failure clue

Each section rebuilt from scratch so the viewer loses place; decoration competes with the spotlighted item.

## Provenance

nateherkai/hyperframes-student-kit .agents/skills/video-storytelling/SKILL.md and reference/patterns/wall-of-slots/

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:design-a-long-form-video-as-one-persistent-world-the-camera-moves-through provenance names 'nateherkai hyperframes student kit'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:design-a-long-form-video-as-one-persistent-world-the-camera-moves-through provenance names 'hyperframes'
