# Author a measured show reel from brief to probed MP4

Method · `method:author-a-measured-show-reel-from-brief-to-probed-mp4`

Choose the lane (idea vs product film), probe the renderer read-only, author deterministic scenes, review style frames and contact sheets, rebuild the weakest beat, then deliver only an ffprobe-measured export.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-show-reel/references/art-direction.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: explainer video, motion graphics pipeline, product film, show reel
- 'explainer video' also names, in rank order: `skill:render-box-explainer`, `method:code-drawn-video-where-the-user-picks-only-the-style`, `repo:vincentsch/explainroo`
- 'show reel' also names, in rank order: `skill:render-box-showreel-breakdown-and-tool-demo`

## When to use

Any authored video from an idea or product: explainer, kinetic type, logo intro, 3D scene, data-viz animation, short.

## Decide

Idea lane (no product claim, real UI or brand on screen) skips source and rights registers and the three-concept comparison; anything showing a product fact takes the full method. Never skip a render: a storyboard or HTML alone is a hold.

## Inputs

Objective, audience, channel, duration, aspect, fps, size cap, rights, available renderer and fonts.

## Method

Label defaults as assumptions (16:9 1080p 30 fps, ~2.5 s per beat); probe the renderer without installing; author with a seeked, seed-free timeline; render three style frames and look; render a half-scale draft and read its contact sheet and cut strips; record keep/fix/rebuild per segment and spend the revision budget on the weakest scene; re-render the edited segment plus both cut boundaries; export and measure.

## Expected artifact

MP4 plus a delivery report listing codec, size, fps, duration, bytes and sha256 from ffprobe, and the checks not observed.

## Check

ffprobe facts match the brief; text read at delivery size, not full-resolution stills; motion check shows no unintended freeze or flash.

## Failure clue

A pass claimed from stills; an old approved draft standing in for the new export; tiny crowded labels only visible at full resolution.

## Provenance

rlaope/oh-my-hermes skills/omh-show-reel/SKILL.md and .claude/agent-skills/omh-show-reel/references (render-qa-delivery.md, procedure.md); upstream revfactory/showreel@64521220

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:author-a-measured-show-reel-from-brief-to-probed-mp4 provenance names 'rlaope oh my hermes'
- verifies [MP4](../format/mp4.md) (`format:mp4`): method:author-a-measured-show-reel-from-brief-to-probed-mp4 expected_artifact names 'mp4'
