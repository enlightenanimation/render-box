# Plan animated inserts from a word-timed transcript

Method · `method:plan-animated-inserts-from-a-word-timed-transcript`

Read the transcript of a selected range and plan scenes: one idea per scene, the visual technique that tells it, and sound effects placed on words.

- Source: https://github.com/erhanmeydan/kilnframe
- Also called: b-roll animation plan, insert plan, motion graphics plan

## When to use

An editor selects seconds of talking video that need an animated overlay or cutaway.

## Decide

Illustrate the point, number or process, not every word; one idea per scene of about 3 to 8 seconds; choose a technique per scene.

## Inputs

Word-timed transcript of the range, style preset, available techniques.

## Method

Find the idea in the speech, split into scenes, give each a concrete on-screen description, technique and word anchors for entrances and sound effects; hand the plan to a code-writing step.

## Expected artifact

A JSON scene plan with timings, techniques and SFX anchors.

## Check

Scenes cover the range without gaps; each anchor word exists in the transcript.

## Failure clue

Scenes that illustrate filler; anchors to words that are not spoken.

## Provenance

erhanmeydan/kilnframe packages/core/prompts/plan.md

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`)
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)

## Linked from

- [Anchor video events to script moments so a new delivery retimes the edit](anchor-video-events-to-script-moments-so-a-new-delivery-retimes-the-edit.md) (`method:anchor-video-events-to-script-moments-so-a-new-delivery-retimes-the-edit`) alternative to this
