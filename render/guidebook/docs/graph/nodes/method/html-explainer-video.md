# Make a one-minute HTML explainer video clocked by the voice

Method · `method:html-explainer-video`

Write a hook-benefit-tutorial-try script, voice it, and draw every HTML scene from one clock whose times are the voice's word timestamps, render frame by frame at 2x, check the film, then edit with captions, music and effects.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/html-explainer-video/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: html explainer, voice clock animation, word-timed video

## When to use

A product, feature or idea needs a short finished explainer in any look.

## Decide

Times come from named words, never hand-typed seconds; every claim comes from a facts file; something changes on nearly every phrase.

## Inputs

Facts file, the brand look measured from its site, voice with word timestamps, scene engine script.

## Method

Measure the look into CSS; write script from facts; voice it and get word times; build scenes as functions of the film clock keyed to word names; run the film checker in every look and camera setting; preview at 1x with sound at -14 LUFS; render; export and verify the file; score with two blind judges and fix what both name.

## Expected artifact

A one-minute MP4 explainer with captions, music and sound effects.

## Check

Film checker (enlarged pictures, two headlines at once, words at edges or under the camera) passes; exported file verified; two blind judges agree.

## Failure clue

Beats landing early or late from reading-speed timing; claims not in the facts file; checking the timeline instead of the exported file.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/html-explainer-video/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:html-explainer-video provenance names 'mengto skills'
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): read in mengto/skills at 6f5ed48224e2: agent-skills/media/html-explainer-video/demo/film.css names 'three', which op:web.capture runs (tool:three)

## Linked from

- [Make a word-timed explainer video from a script and scene code](make-a-word-timed-explainer-video-from-script-and-scene-code.md) (`method:make-a-word-timed-explainer-video-from-script-and-scene-code`) alternative to this
- [Explainer film layout check](../verifier/explainer-film-layout-check.md) (`verifier:explainer-film-layout-check`) verifies this
