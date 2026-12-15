# Storyboard a code video before writing code

Method · `method:storyboard-a-code-video-before-writing-code`

Ask the agent to storyboard shots before coding a Remotion or HTML video, then revise single shots by one note at a time; draft with motion blur off and half resolution, and describe quality with reference videos and camera vocabulary rather than adjectives.

- Source: https://github.com/joeseesun/opus-video-prompts/blob/7977c807781d4ba7c235247b8899a72575a30d00/prompts/12-remotion-app-promo-1.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/joeseesun/opus-video-prompts)
- Also called: plan before code, remotion storyboard

## When to use

Making a short promo or explainer with a code-video framework.

## Decide

Plan shots first; give one revision note per turn.

## Inputs

Product or topic, length, style references.

## Method

1) Prompt for a storyboard and plan with timings. 2) Approve, then code. 3) Preview drafts cheaply (half resolution, no motion blur, studio scrubbing). 4) Revise individual shots by single notes.

## Expected artifact

A storyboard plus a rendered video whose shots match it.

## Check

Shot list timings sum to the target length; each revision changes only the named shot.

## Failure clue

Agent codes immediately and later changes ripple through every scene.

## Provenance

joeseesun/opus-video-prompts prompts/12-remotion-app-promo-1.md, 13, 07 @7977c807 (Danny Stuart's write-up)

## Links

- part of [opus-video-prompts](../repo/joeseesun--opus-video-prompts.md) (`repo:joeseesun/opus-video-prompts`): method:storyboard-a-code-video-before-writing-code provenance names 'joeseesun opus video prompts'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): method:storyboard-a-code-video-before-writing-code summary names 'remotion'
