# Specialist chain for Manim films: brief, mathematics, storyboard, scene

Method · `method:specialist-chain-brief-math-storyboard-scene-for-manim-films`

Split a mathematical film into owned artifacts written by separate specialists (brief with acceptance criteria, verified mathematics dossier, timed 6-8 shot storyboard, one self-contained ThreeDScene), each reviewed, with the harness writing files and keeping failed attempts and render evidence.

- Source: https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/src/astra/prompts.py
- First published 2025-01-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/HarleyCoops/Math-To-Manim)
- Also called: brief storyboard scene, manim film pipeline, math film, staged agent chain

## When to use

A novel or paper-level mathematical idea must become a 70-240 s film that is correct and readable.

## Decide

Keep each specialist to its artifact (no code in brief or maths); a visual metaphor is never called a proof; claim success only with a completed manifest and MP4.

## Inputs

Request with duration and audience; optional source paper or formal proof.

## Method

Brief: learner, central question, prerequisite graph, terms, scope, acceptance criteria (<800 words). Mathematics: definitions, hypotheses, formulas, parametrisations, worked numbers checked with tools, what is proved versus illustrated, sources. Storyboard: 6-8 timed shots with camera moves, colour semantics, exact on-screen LaTeX, reserved overlay bands, summary tableau. Scene: one ThreeDScene with camera moves through the camera API, modest surface resolution, at most one principal formula and two short lines at once, pauses for reading. Render, extract frames, review.

## Expected artifact

A rendered MP4 plus all intermediate artifacts and reviews.

## Check

Static source checks, local render, frame extraction and review of stills; stills do not prove motion, so watch the MP4.

## Failure clue

Labels hidden behind surfaces; claims of verification without numeric evidence; cramped overlays.

## Provenance

https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/src/astra/prompts.py ; https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/AGENTS.md

## Links

- part of [Math-To-Manim](../repo/harleycoops--math-to-manim.md) (`repo:harleycoops/math-to-manim`): method:specialist-chain-brief-math-storyboard-scene-for-manim-films provenance names 'harleycoops math to manim'
- requires [Plan an explainer from a reverse prerequisite tree](plan-an-explainer-from-a-reverse-prerequisite-tree.md) (`method:plan-an-explainer-from-a-reverse-prerequisite-tree`): method:specialist-chain-brief-math-storyboard-scene-for-manim-films method names 'prerequisite graph'
- uses [manim.render](../op/manim.render.md) (`op:manim.render`): read in harleycoops/math-to-manim at 67c3b4e32994: AGENTS.md names 'manim', which op:manim.render runs (tool:manim)
- uses [manim](../tool/manim.md) (`tool:manim`): method:specialist-chain-brief-math-storyboard-scene-for-manim-films provenance names 'manim'
