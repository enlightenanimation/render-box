# Build an unambiguous Blender blockout as the guide clip for a video-to-video pass

Method · `method:build-an-unambiguous-blockout-as-the-guide-clip-for-a-video-pass`

The blockout owns camera, framing, timing, mass positions and trajectories while the video model invents the look, so fix each proxy's identity in geometry first and prompt second, and judge on a synced side-by-side of playblast and result.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/dcc/blender/scenario-blender-blockout/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: blockout playblast, previs for video model, render to real

## When to use

A brief or reference image must become a reference clip for a video model that copies motion and layout.

## Decide

Spend effort on removing ambiguity, not on detail: crude is fine, ambiguous is not.

## Inputs

Brief or reference image, shot length, camera intent.

## Method

Build proxies with get-or-create-by-name builders so scripts rerun; give every proxy an unmistakable silhouette and orientation; animate camera and masses; playblast; run the video pass with the playblast as reference; review on a synced side-by-side and fix misread proxies in geometry before touching the prompt.

## Expected artifact

A playblast guide clip and the realized video.

## Check

Side-by-side: every proxy came back as the intended object, moving the intended way.

## Failure clue

A bent pole becomes a snake, loose limb blocks become extra people, a car drives backward: identity was left ambiguous.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/dcc/blender/scenario-blender-blockout/SKILL.md ; scripts/examples/

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:build-an-unambiguous-blockout-as-the-guide-clip-for-a-video-pass provenance names 'scenario labs skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:build-an-unambiguous-blockout-as-the-guide-clip-for-a-video-pass provenance names 'blender'
