# Reconstruct a splat from video through typed agent tools with a frozen holdout

Method · `method:reconstruct-a-splat-from-video-through-typed-agent-tools-with-a-frozen-holdout`

An agent turns a casual video into a Gaussian splat and mesh with typed tools only: default pipeline first, held-out frames frozen before training, decisions from held-out comparisons, extras only when the goal needs them.

- Source: https://github.com/voyager-so/vauss/blob/d4b31126c1e7473b147e153b9be08a4fbf6683a9/crates/splat-agent/src/prompt.md
- First published 2026-11-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/voyager-so/vauss)
- Also called: gaussian splat mcp, reconstruction agent, video to splat agent

## When to use

Reconstructing a scene or object from one video with an agent in the loop.

## Decide

Code owns processes, budgets and the evaluation split; the agent owns judgement. Moving distractors are masked before SfM; removing a static object is an edit after training. Claim no metric scale without a known distance.

## Inputs

Video, goal text, run directory, tool list.

## Method

1) Call the default pipeline. 2) Inspect held-out comparison images and metrics. 3) Diagnose defects and retry with changed settings. 4) Mask distractors or edit objects only when asked. 5) Extract mesh if requested. 6) Finish with outputs and a report, or needs_input.

## Expected artifact

PLY splat, optional GLB mesh, held-out metrics and an honest report.

## Check

Held-out PSNR/SSIM/LPIPS from a split frozen before training; renders viewed by the agent.

## Failure clue

Split redefined after training; scale claimed from monocular video; stages rebuilt by hand instead of the default pipeline.

## Provenance

voyager-so/vauss crates/splat-agent/src/prompt.md; docs/agents.md

## Links

- part of [vauss](../repo/voyager-so--vauss.md) (`repo:voyager-so/vauss`): method:reconstruct-a-splat-from-video-through-typed-agent-tools-with-a-frozen-holdout provenance names 'voyager so vauss'
