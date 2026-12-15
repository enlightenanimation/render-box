# Follow a long tutorial as the build spec

Method · `method:follow-a-long-tutorial-as-the-build-spec`

Have the agent read a long tutorial's transcript and frames, write the shot plan, rebuild stage by stage with the tutorial's free assets and its own scatter and rig code, comparing a test still to the reference each stage.

- Source: https://github.com/mromidev/claude-blender-skills/blob/567116bf3514ce0e469c2cb5cb04fa974fca217a/README.md
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/mromidev/claude-blender-skills)
- Also called: recreate tutorial scene, scatter system, tutorial driven

## When to use

Making an ultra-realistic environment shot where prompting alone gives generic results.

## Decide

Agent writes code, cameras and render settings; models come from the tutorial's free or open assets; replace paid add-ons with own code after reading it.

## Inputs

A 1h+ tutorial with free assets, its transcript, captured frames.

## Method

Read the whole transcript; capture opening frames and detect cuts; write PLAN.md; build in stages; after each stage render a small still beside the reference frame and fix before moving on; hand compare loops to a cheaper sub-agent; benchmark render settings and state render time before starting.

## Expected artifact

A staged .blend, test stills per stage, an overnight render.

## Check

Per-stage still versus reference frame comparison.

## Failure clue

Installing unread add-ons; sculpting assets from scratch; renders started without a time estimate.

## Provenance

https://github.com/mromidev/claude-blender-skills (skills/blender-forest/SKILL.md)

## Links

- part of [claude-blender-skills](../repo/mromidev--claude-blender-skills.md) (`repo:mromidev/claude-blender-skills`): method:follow-a-long-tutorial-as-the-build-spec provenance names 'mromidev claude blender skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:follow-a-long-tutorial-as-the-build-spec provenance names 'blender'
