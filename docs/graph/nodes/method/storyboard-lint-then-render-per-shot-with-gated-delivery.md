# Storyboard, lint, render per shot, then gate delivery

Method · `method:storyboard-lint-then-render-per-shot-with-gated-delivery`

For a code-drawn explainer or art animation, lock one style and palette, write a shot table (time, object, action, camera move, on-screen text of at most 8 characters, technique), lint it, render each 2-6 s shot as its own clip from parametric specs or scene code, run per-shot QA, concat with ffmpeg and let a delivery script refuse red results.

- Source: https://github.com/alchaincyf/huashu-art-motion/blob/a6fccc853406f7e5ba844010098817ec31164ffd/README.en.md
- First published 2026-10-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/alchaincyf/huashu-art-motion)
- Also called: code animation pipeline, explainer animation, huashu, shot table, storyboard lint
- 'explainer animation' also names, in rank order: `method:build-browser-motion-graphics-that-move-like-video-not-slides`
- 'shot table' also names, in rank order: `method:bound-a-storyboard-prompt-by-the-assets-you-can-build`

## When to use

A narrated explainer or stylised art animation must be produced by code and handed over reliably.

## Decide

Weaker models follow the single rail (shot table first, only named files); stronger models may compose libraries and write renderers but still deliver through the gate.

## Inputs

Topic or script, optional voiceover, palette, chosen animation grammar or style card.

## Method

Lock style, palette (3-6 colours, no blue-purple default) and character policy in three lines. Write one row per shot; open on a concrete small action, carry one example through, keep text-led shots under 30 percent, vary composition between neighbours. Run the storyboard lint (also against the script so on-screen numbers match narration) until green. Render each shot at one size and fps from a parametric spec (max 8 s each) or registered scene code; pull stills at fixed times and line them up to catch shots in a foreign style. Run QA per shot, concat with hard cuts, mux the voiceover, run the delivery script, which copies the film only on green or yellow and writes the delivery note.

## Expected artifact

A finished mp4 plus a delivery note with gate, QA and per-shot results.

## Check

Storyboard lint green, per-shot QA, stills strip review, delivery script not red.

## Failure clue

A shot that looks lifted from another film, or numbers on screen that differ from the narration.

## Provenance

https://github.com/alchaincyf/huashu-art-motion/blob/a6fccc853406f7e5ba844010098817ec31164ffd/SKILL.md

## Links

- part of [huashu-art-motion](../repo/alchaincyf--huashu-art-motion.md) (`repo:alchaincyf/huashu-art-motion`): method:storyboard-lint-then-render-per-shot-with-gated-delivery provenance names 'alchaincyf huashu art motion'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:storyboard-lint-then-render-per-shot-with-gated-delivery expected_artifact names 'mp4'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:storyboard-lint-then-render-per-shot-with-gated-delivery summary names 'ffmpeg'
